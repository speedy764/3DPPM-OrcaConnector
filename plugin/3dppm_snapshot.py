# SPDX-License-Identifier: AGPL-3.0-or-later
# /// script
# requires-python = ">=3.12"
# dependencies = []
#
# [tool.orcaslicer.plugin]
# name = "3DPPM Snapshot"
# description = "Liest Prozess-, Filament- und Objekteinstellungen lokal aus OrcaSlicer."
# version = "0.1.0"
# ///

import orca

PROCESS_KEYS = ("layer_height", "wall_loops", "sparse_infill_density")
FILAMENT_KEYS = ("filament_type", "nozzle_temperature", "filament_flow_ratio")

PAGE = """<!doctype html>
<html lang="de">
<meta charset="utf-8">
<title>3DPPM Snapshot</title>
<h2>3DPPM Snapshot</h2>
<p>Lokale Momentaufnahme der OrcaSlicer-Einstellungen.</p>
<button id="refresh" type="button">Snapshot lesen</button>
<p id="status" role="status">Warte auf OrcaSlicer …</p>
<pre id="snapshot"></pre>
<script>
  const statusLine = document.querySelector('#status');
  const output = document.querySelector('#snapshot');
  let latestRequest = 0;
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
    if (message.requestId !== latestRequest) return;
    clearTimeout(timeout);
    statusLine.textContent = message.ok ? 'Snapshot empfangen.' : 'Snapshot fehlgeschlagen.';
    output.textContent = message.ok
      ? JSON.stringify(message.snapshot, null, 2)
      : message.error;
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
    def get_name(self):
        return "3DPPM Snapshot"

    def get_ui(self):
        return PAGE

    def on_message(self, data):
        if not isinstance(data, dict) or data.get("type") != "snapshot":
            return
        request_id = data.get("requestId")
        if type(request_id) is not int:
            return
        try:
            reply = {"ok": True, "snapshot": read_snapshot()}
        except (RuntimeError, ValueError, TypeError) as error:
            reply = {"ok": False, "error": str(error)}
        self.post_message({"requestId": request_id, **reply})


@orca.plugin
class SnapshotPlugin(orca.base):
    def register_capabilities(self):
        orca.register_capability(SnapshotPage)
