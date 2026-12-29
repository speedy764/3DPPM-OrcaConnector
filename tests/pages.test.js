// SPDX-License-Identifier: AGPL-3.0-or-later
const { strict: assert } = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const source = fs.readFileSync(path.join(__dirname, '../plugin/3dppm_snapshot.py'), 'utf8');
const script = source.match(/<script>([\s\S]+?)<\/script>/)[1];
const elements = new Map();
const outgoing = [];
let receive;
function element(id) {
  if (!elements.has(id)) elements.set(id, {
    textContent: '', value: '', options: [], handlers: {},
    addEventListener(event, callback) { this.handlers[event] = callback; },
    replaceChildren(...children) { this.options = children; this.value = ''; },
    add(option) { this.options.push(option); },
  });
  return elements.get(id);
}
const bridge = {
  onMessage(callback) { receive = callback; },
  postMessage(message) { outgoing.push(message); },
};
vm.runInNewContext(script, {
  document: { getElementById: element, querySelector: selector => element(selector.slice(1)) },
  window: { orca: bridge },
  Option: function (textContent, value) { Object.assign(this, { textContent, value }); },
  setTimeout() {}, clearTimeout() {}, setInterval() {},
});

element('base').value = 'http://127.0.0.1:8765/api/v1';
element('token').value = 'synthetic';
element('connection').handlers.submit({ preventDefault() {} });
assert.equal(element('token').value, '');
const connection = outgoing.at(-1);
receive({ channel: 'api', ...connection, ok: true, data: '1.0.0' });
assert.equal(outgoing.at(-1).kind, 'profiles');

element('profiles').value = 'first-profile';
element('profiles').handlers.change();
const first = outgoing.at(-1);
element('profiles').value = 'second-profile';
element('profiles').handlers.change();
const second = outgoing.at(-1);
assert.notEqual(first.requestId, second.requestId);
assert.equal(second.identity, 'second-profile');

element('refresh').handlers.click();
assert.equal(outgoing.at(-1).type, 'snapshot');

function answerAttempt(requestId, id) {
  receive({ channel: 'api', kind: 'attempts', requestId, ok: true, data: {
    items: [{ id, attempt_no: 1, name: id, is_best: true, status_code: 'rated' }],
    page: { total: 1, next_offset: null },
    best_attempt_id: id,
  } });
}
answerAttempt(second.requestId, 'current-attempt');
answerAttempt(first.requestId, 'obsolete-attempt');
assert.equal(element('attempts').options.length, 2);
assert.equal(element('attempts').options[1].value, 'current-attempt');
assert.match(element('best').textContent, /current-attempt/);
element('attempts').value = 'current-attempt';
element('attempts').handlers.change();
const parameters = outgoing.at(-1);
receive({ channel: 'api', kind: 'parameters', requestId: parameters.requestId, ok: false, error: '403' });
assert.equal(element('parameters-retry').hidden, false);
element('parameters-retry').onclick();
assert.equal(outgoing.at(-1).identity, 'current-attempt');
assert.notEqual(outgoing.at(-1).requestId, parameters.requestId);
console.log('Pages: Snapshot bleibt bedienbar, veraltete Auswahlantwort verworfen.');
