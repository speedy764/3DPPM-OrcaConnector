# SPDX-License-Identifier: AGPL-3.0-or-later
# /// script
# requires-python = ">=3.12"
# dependencies = []
#
# [tool.orcaslicer.plugin]
# name = "3DPPM Snapshot"
# description = "Zeigt 3DPPM-Profile, Versuche und lokale OrcaSlicer-Snapshots."
# version = "0.2.0"
# ///

import http.client
import ipaddress
import json
import queue
import re
import threading
import urllib.error
import urllib.parse
import urllib.request

import orca

PROCESS_KEYS = ("layer_height", "wall_loops", "sparse_infill_density")
FILAMENT_KEYS = ("filament_type", "nozzle_temperature", "filament_flow_ratio")
MAX_BODY = 2 * 1024 * 1024
PAGE_LIMIT = 25
ENDPOINTS = ("profiles", "attempts", "parameters")


class ApiError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api_base(value):
    if not isinstance(value, str) or re.search(r"[\x00-\x20\x7f\\]", value):
        raise ApiError("Ungültige API-Adresse.")
    try:
        parts = urllib.parse.urlsplit(value)
        port = parts.port
        if not parts.hostname or parts.username is not None or parts.password is not None:
            raise ValueError
        if "?" in value or "#" in value or parts.path.rstrip("/") not in ("", "/api/v1"):
            raise ValueError
        if parts.scheme == "http" and ipaddress.ip_address(parts.hostname).is_loopback:
            pass
        elif parts.scheme != "https":
            raise ValueError
        if port == 0:
            raise ValueError
    except ValueError:
        raise ApiError("API-Adresse mit HTTPS oder HTTP an einer numerischen Loopback-Adresse angeben.") from None
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, "/api/v1", "", ""))


def opaque_id(value):
    return isinstance(value, str) and 1 <= len(value) <= 256


def require(condition):
    if not condition:
        raise ApiError("Ungültige oder inkompatible API-Antwort.")


def page_data(kind, payload, identity, offset):
    require(isinstance(payload.get("items"), list) and isinstance(payload.get("page"), dict))
    items, page = payload["items"], payload["page"]
    require(all(type(page.get(key)) is int for key in ("limit", "offset", "total")))
    require(1 <= page["limit"] <= 200 and page["offset"] == offset and page["total"] >= 0)
    require(len(items) <= page["limit"] and "next_offset" in page)
    next_offset = page["next_offset"]
    require(next_offset is None or (
        type(next_offset) is int and offset < next_offset <= 2147483647
    ))
    if kind == "attempts":
        require(payload.get("profile_id") == identity and "best_attempt_id" in payload)
        require(payload["best_attempt_id"] is None or opaque_id(payload["best_attempt_id"]))
    elif kind == "parameters":
        require(payload.get("attempt_id") == identity)
        require(payload.get("representation") == "stored_attempt_snapshot")
    for item in items:
        require(isinstance(item, dict) and opaque_id(item.get("id")))
        if kind in ("profiles", "attempts"):
            require(isinstance(item.get("name"), str) and isinstance(item.get("status_code"), str))
            if kind == "profiles":
                require("best_attempt_id" in item and (
                    item["best_attempt_id"] is None or opaque_id(item["best_attempt_id"])
                ))
            else:
                require(type(item.get("attempt_no")) is int and item["attempt_no"] >= 0)
                require(type(item.get("is_best")) is bool and "total_score" in item)
                score = item["total_score"]
                require(score is None or (type(score) in (int, float) and 1 <= score <= 5))
        else:
            require(all(isinstance(item.get(key), str) and item[key] for key in (
                "key", "scope", "value_type", "value_state", "assignment_state", "key_kind"
            )))
            require("value_text" in item and "unit" in item)
            require(all(item[key] is None or isinstance(item[key], str) for key in ("value_text", "unit")))
            require(item["value_state"] in ("recorded", "missing", "native_nil"))
            require(item["value_state"] == "missing" or isinstance(item["value_text"], str))
    return payload


class ReadApi:
    def __init__(self, base, token="", timeout=3):
        self.base = api_base(base)
        if not isinstance(token, str) or (token and not re.fullmatch(r"[!-~]{1,2048}", token)):
            raise ApiError("Ungültiges Tokenformat.")
        self._token = token
        self._timeout = timeout
        self._opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())

    def _get(self, path, protected=True):
        headers = {"Accept": "application/json"}
        if protected and self._token:
            headers["Authorization"] = "Bearer " + self._token
        req = urllib.request.Request(self.base + path, headers=headers, method="GET")
        try:
            with self._opener.open(req, timeout=self._timeout) as response:
                body = response.read(MAX_BODY + 1)
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
            message = {
                401: "Anmeldung erforderlich oder Token ungültig (401).",
                403: "Leseberechtigung fehlt (403).",
                404: "Route oder Datensatz nicht gefunden (404).",
            }.get(status)
            if message is None:
                message = ("API vorübergehend nicht verfügbar" if 500 <= status < 600
                           else "API-Anfrage abgelehnt") + f" ({status})."
            raise ApiError(message) from None
        except (OSError, http.client.HTTPException) as error:
            if isinstance(getattr(error, "reason", error), PermissionError):
                raise ApiError(
                    "OrcaSlicer-Netzwerkfreigabe fehlt. Den API-Host in den Plugin-Berechtigungen freigeben."
                ) from None
            raise ApiError("API offline oder Zeitlimit überschritten.") from None
        require(len(body) <= MAX_BODY)
        try:
            payload = json.loads(body)
        except (ValueError, RecursionError):
            raise ApiError("API-Antwort ist kein gültiges JSON.") from None
        require(isinstance(payload, dict))
        return payload

    def health(self):
        data = self._get("/health", protected=False)
        version = data.get("contract_version")
        require(data.get("status") == "ok" and type(data.get("api_major")) is int
                and data["api_major"] == 1 and isinstance(version, str)
                and re.fullmatch(r"1\.[0-9]+\.[0-9]+", version) is not None)
        return version

    def listing(self, kind, identity=None, offset=0):
        require(kind in ENDPOINTS and type(offset) is int and 0 <= offset <= 2147483647)
        if kind == "profiles":
            path = "/profiles"
        else:
            require(opaque_id(identity))
            # A dot-only path segment is normalized by some HTTP stacks.
            segment = urllib.parse.quote(identity, safe="")
            if identity in (".", ".."):
                segment = segment.replace(".", "%2E")
            path = (f"/profiles/{segment}/attempts" if kind == "attempts"
                    else f"/attempts/{segment}/parameters")
        return page_data(kind, self._get(f"{path}?limit={PAGE_LIMIT}&offset={offset}"), identity, offset)


def api_job(results, slots, client, action, identity, offset):
    try:
        data = client.health() if action == "connect" else client.listing(action, identity, offset)
        results.put({"ok": True, "data": data})
    except ApiError as error:
        results.put({"ok": False, "error": str(error)})
    except Exception:
        results.put({"ok": False, "error": "API-Abfrage konnte nicht verarbeitet werden."})
    finally:
        slots.release()

PAGE = """<!doctype html>
<html lang="de">
<meta charset="utf-8">
<title>3DPPM Snapshot</title>
<h2>3DPPM API</h2>
<form id="connection">
  <label>API-Adresse <input id="base" type="url" required size="38"
    value="http://127.0.0.1:8765/api/v1"></label>
  <label>Lesetoken <input id="token" type="password" maxlength="2048" autocomplete="off"></label>
  <button type="submit">Verbindung testen</button>
</form>
<p id="api-status" role="status">Getrennt.</p>
<button id="api-retry" type="button" hidden>Listenabfrage wiederholen</button>
<p><label>Profil <select id="profiles"></select></label>
  <button id="profiles-next" type="button" disabled>Weitere Profile</button></p>
<p><label>Versuch <select id="attempts"></select></label>
  <button id="attempts-next" type="button" disabled>Weitere Versuche</button></p>
<p id="best"></p>
<p id="parameters-status" role="status"></p>
<button id="parameters-retry" type="button" hidden>Parameter erneut lesen</button>
<table id="parameters-table" hidden>
  <thead><tr><th>Parameter</th><th>Gespeicherter Wert</th><th>Einheit</th>
    <th>Typ / Bereich</th><th>Zuordnung</th><th>Lokaler Prozesswert</th></tr></thead>
  <tbody id="parameters"></tbody>
</table>
<button id="parameters-next" type="button" disabled>Weitere Parameter</button>
<h2>3DPPM Snapshot</h2>
<p>Lokale Momentaufnahme der OrcaSlicer-Einstellungen.</p>
<button id="refresh" type="button">Snapshot lesen</button>
<p id="status" role="status">Warte auf OrcaSlicer …</p>
<pre id="snapshot"></pre>
<script>
  const statusLine = document.querySelector('#status');
  const output = document.querySelector('#snapshot');
  let latestRequest = 0;
  let localValues = {};
  const el = id => document.getElementById(id);
  const pending = new Map();
  const offsets = {};
  const parameterRows = new Map();
  const retries = new Map();
  let nextApiId = 0;
  const kinds = ['profiles', 'attempts', 'parameters'];

  function reset(kind, caption) {
    pending.delete(kind);
    retries.delete(kind);
    updateRetryButtons();
    offsets[kind] = null;
    el(kind + '-next').disabled = true;
    if (kind === 'parameters') {
      parameterRows.clear();
      renderParameters();
      el('parameters-status').textContent = caption;
    } else {
      el(kind).replaceChildren(new Option(caption, ''));
    }
  }
  function ask(kind, identity = null, offset = 0, connection = {}) {
    const requestId = ++nextApiId;
    retries.delete(kind);
    updateRetryButtons();
    pending.set(kind, {requestId, identity, offset, started: Date.now()});
    if (kind !== 'connect') el(kind + '-next').disabled = true;
    el(kind === 'parameters' ? 'parameters-status' : 'api-status').textContent = 'Lädt …';
    window.orca.postMessage({type: 'api', kind, requestId, identity, offset, ...connection});
  }
  function renderParameters() {
    const rows = [...parameterRows.values()].map(item => {
      const tr = document.createElement('tr');
      const local = item.scope === 'process' && item.key_kind === 'technical_name' &&
        item.assignment_state === 'not_applicable' && !item.array_values &&
        Object.hasOwn(localValues, item.key) ? localValues[item.key] : null;
      const value = item.value_state === 'recorded' ? JSON.stringify(item.value_text)
        : item.value_state === 'missing' ? 'Fehlt' : JSON.stringify(item.value_text) + ' (native nil)';
      const assignment = item.assignment_state === 'known' ? JSON.stringify(item.assignments)
        : item.assignment_state === 'unknown' ? 'Unbekannt' : 'Entfällt';
      for (const cell of [item.key, value, item.unit ?? '', item.value_type + ' / ' + item.scope,
        assignment, local == null ? '—' : JSON.stringify(local)]) {
        const td = document.createElement('td');
        td.textContent = cell;
        tr.append(td);
      }
      return tr;
    });
    el('parameters').replaceChildren(...rows);
    el('parameters-table').hidden = !rows.length;
  }
  for (const kind of kinds) reset(kind, '');
  el('connection').addEventListener('submit', event => {
    event.preventDefault();
    for (const kind of kinds) reset(kind, '');
    el('best').textContent = '';
    const token = el('token').value;
    el('token').value = '';
    ask('connect', null, 0, {base: el('base').value, token});
  });
  el('profiles').addEventListener('change', () => {
    reset('attempts', 'Versuch auswählen');
    reset('parameters', '');
    el('best').textContent = '';
    if (el('profiles').value) ask('attempts', el('profiles').value);
  });
  el('attempts').addEventListener('change', () => {
    reset('parameters', '');
    if (el('attempts').value) ask('parameters', el('attempts').value);
  });
  for (const kind of kinds) {
    el(kind + '-next').onclick = () => {
      const identity = kind === 'attempts' ? el('profiles').value
        : kind === 'parameters' ? el('attempts').value : null;
      if (offsets[kind] != null) ask(kind, identity, offsets[kind]);
    };
  }
  setInterval(() => {
    for (const [kind, current] of pending) {
      if (Date.now() - current.started > 15000) {
        pending.delete(kind);
        showApiError(kind, 'Zeitlimit überschritten.', current);
      } else {
        window.orca.postMessage({type: 'poll', requestId: current.requestId});
      }
    }
  }, 250);
  function updateRetryButtons() {
    el('api-retry').hidden = !retries.has('profiles') && !retries.has('attempts');
    el('parameters-retry').hidden = !retries.has('parameters');
  }
  function retry(kind) {
    const request = retries.get(kind);
    if (request) ask(kind, request.identity, request.offset);
  }
  el('api-retry').onclick = () => retry(retries.has('attempts') ? 'attempts' : 'profiles');
  el('parameters-retry').onclick = () => retry('parameters');
  function showApiError(kind, error, current) {
    if (kind !== 'connect') retries.set(kind, current);
    updateRetryButtons();
    if (kind !== 'connect') el(kind + '-next').disabled = offsets[kind] == null;
    el(kind === 'parameters' ? 'parameters-status' : 'api-status').textContent = error;
  }
  function apiReply(message) {
    const kind = message.kind;
    const current = pending.get(kind);
    if (!current || current.requestId !== message.requestId) return;
    pending.delete(kind);
    if (!message.ok) return showApiError(kind, message.error, current);
    const data = message.data;
    if (kind === 'connect') {
      ask('profiles');
      el('api-status').textContent = 'API ' + data + ' erreichbar. Lese Profile …';
      return;
    }
    el('api-status').textContent = 'Verbunden.';
    offsets[kind] = data.page.next_offset;
    el(kind + '-next').disabled = offsets[kind] == null;
    if (kind === 'parameters') {
      for (const item of data.items) parameterRows.set(item.id, item);
      renderParameters();
      el('parameters-status').textContent = data.page.total
        ? parameterRows.size + ' von ' + data.page.total + ' gespeicherten Parametern.'
        : 'Keine gespeicherten Parameter.';
      return;
    }
    const target = el(kind);
    if (!current.offset) target.replaceChildren(new Option(data.page.total
      ? (kind === 'profiles' ? 'Profil auswählen' : 'Versuch auswählen')
      : (kind === 'profiles' ? 'Keine Profile' : 'Keine Versuche'), ''));
    const visible = new Set([...target.options].map(option => option.value));
    for (const item of data.items) {
      if (visible.has(item.id)) continue;
      visible.add(item.id);
      const label = kind === 'profiles' ? item.name : 'Nr. ' + item.attempt_no + ' · ' + item.name +
        (item.is_best ? ' · Bester Versuch' : '');
      target.add(new Option(label + ' · ' + item.status_code, item.id));
    }
    if (kind === 'attempts') {
      el('best').textContent = data.best_attempt_id == null ? 'Kein bester Versuch markiert.'
        : 'Bester Versuch: ' + ([...target.options].find(option => option.value === data.best_attempt_id)
          ?.textContent ?? 'auf einer weiteren Seite');
    }
  }
  let timeout;
  function refresh() {
    const requestId = ++latestRequest;
    clearTimeout(timeout);
    output.textContent = '';
    statusLine.textContent = 'Lese Einstellungen …';
    timeout = setTimeout(() => {
      statusLine.textContent = 'Keine Antwort von OrcaSlicer erhalten.';
    }, 5000);
    window.orca.postMessage({type: 'snapshot', requestId});
  }
  window.orca.onMessage(message => {
    if (message.channel === 'api') return apiReply(message);
    if (message.requestId !== latestRequest) return;
    clearTimeout(timeout);
    statusLine.textContent = message.ok ? 'Snapshot empfangen.' : 'Snapshot fehlgeschlagen.';
    output.textContent = message.ok
      ? JSON.stringify(message.snapshot, null, 2)
      : message.error;
    localValues = message.ok ? message.snapshot.process.edited : {};
    renderParameters();
  });
  document.querySelector('#refresh').addEventListener('click', refresh);
  refresh();
</script>
</html>"""


def values(read_value, keys):
    return {key: read_value(key) for key in keys}


def overrides(item):
    return values(item.config_value, sorted(item.config_keys()))


def read_snapshot():
    bundle = orca.host.preset_bundle()
    edited = bundle.current_process_preset()
    selected = bundle.prints.selected_preset()
    model = orca.host.model()
    return {
        "process": {
            "preset": edited.name,
            "dirty": edited.is_dirty,
            "edited": values(edited.config_value, PROCESS_KEYS),
            "selected": values(selected.config_value, PROCESS_KEYS),
        },
        "filaments": [
            {"slot": slot, "preset": name,
             "values": values(preset.config_value, FILAMENT_KEYS) if preset is not None else None}
            for slot, (name, preset) in enumerate(
                zip(bundle.current_filament_preset_names(), bundle.current_filament_presets(),
                    strict=True), start=1
            )
        ],
        "bundleConfig": values(bundle.full_config_value, PROCESS_KEYS + FILAMENT_KEYS),
        "activePlateIndex": model.current_plate_index(),
        "plateOverrides": {
            "available": False,
            "reason": "OrcaSlicer 2.5.5 stellt keine Plattenkonfiguration über diese API bereit.",
        },
        "objects": [
            {"object": index, "overrides": overrides(obj),
             "volumeOverrides": [overrides(volume) for volume in obj.volumes()]}
            for index, obj in enumerate(model.objects(), start=1)
        ],
    }


class SnapshotPage(orca.pages.PagesPluginCapabilityBase):
    def __init__(self):
        super().__init__()
        self.client = None
        self.jobs = {}
        self.slots = threading.BoundedSemaphore(4)

    def get_name(self):
        return "3DPPM Snapshot"

    def get_ui(self):
        self.client = None
        self.jobs.clear()
        return PAGE

    def on_message(self, data):
        if not isinstance(data, dict):
            return
        request_id = data.get("requestId")
        if type(request_id) is not int:
            return
        if data.get("type") == "api":
            self.start_api_job(request_id, data)
            return
        if data.get("type") == "poll":
            self.poll_api_job(request_id)
            return
        if data.get("type") != "snapshot":
            return
        try:
            reply = {"ok": True, "snapshot": read_snapshot()}
        except (RuntimeError, ValueError, TypeError) as error:
            reply = {"ok": False, "error": str(error)}
        self.post_message({"requestId": request_id, **reply})

    def post_api(self, request_id, kind, reply):
        self.post_message({"channel": "api", "requestId": request_id, "kind": kind, **reply})

    def start_api_job(self, request_id, message):
        kind = message.get("kind")
        if kind != "connect" and kind not in ENDPOINTS:
            return
        if kind == "connect":
            self.client = None
            self.jobs.clear()
        else:
            self.jobs = {key: job for key, job in self.jobs.items() if job[0] != kind}
        try:
            client = (ReadApi(message.get("base"), message.get("token", ""))
                      if kind == "connect" else self.client)
            if client is None:
                raise ApiError("Zuerst die Verbindung testen.")
            if not self.slots.acquire(blocking=False):
                raise ApiError("API-Abfragen laufen noch. Bitte erneut versuchen.")
            results = queue.SimpleQueue()
            try:
                threading.Thread(
                    target=api_job,
                    args=(results, self.slots, client, kind, message.get("identity"), message.get("offset")),
                    daemon=True,
                ).start()
            except Exception:
                self.slots.release()
                raise ApiError("API-Worker konnte nicht starten. OrcaSlicer-Berechtigung prüfen.") from None
            self.jobs[request_id] = (kind, results, client)
        except ApiError as error:
            self.post_api(request_id, kind, {"ok": False, "error": str(error)})

    def poll_api_job(self, request_id):
        job = self.jobs.get(request_id)
        if job is None:
            return
        kind, results, client = job
        try:
            reply = results.get_nowait()
        except queue.Empty:
            return
        del self.jobs[request_id]
        if kind == "connect" and reply["ok"]:
            self.client = client
        self.post_api(request_id, kind, reply)


@orca.plugin
class SnapshotPlugin(orca.base):
    def register_capabilities(self):
        orca.register_capability(SnapshotPage)
