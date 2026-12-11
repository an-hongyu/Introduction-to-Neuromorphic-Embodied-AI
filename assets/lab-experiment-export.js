/* Small shared control for saving the actual state of a browser laboratory. */
(function (root) {
  'use strict';
  root.NEAILabExport = {
    attach({id, title, capture}) {
      const history = [];
      const started = new Date().toISOString();
      const main = document.querySelector('main') || document.body;
      const panel = document.createElement('section');
      panel.style.cssText = 'margin:16px 0;padding:12px;border:1px solid #cbd5e1;border-radius:8px;display:flex;align-items:center;gap:12px;flex-wrap:wrap';
      const button = document.createElement('button');
      button.type = 'button'; button.id = 'save-experiment'; button.textContent = 'Save experiment';
      const note = document.createElement('span');
      note.textContent = 'Download the current parameters and results as JSON.';
      panel.append(button, note); main.append(panel);
      const record = () => {
        const current = capture();
        return root.NEAIExperimentExport.makeRecord({
          experiment: {id, title, kind: 'browser-teaching-model'}, ...current,
          protocol: {session_started_at: started, control_history: history.slice(), ...current.protocol}
        });
      };
      button.addEventListener('click', () => root.NEAIExperimentExport.download(record(), id + '-experiment.json'));
      const observe = event => {
        const control = event.target.closest('input,select,button');
        if (!control || control === button || (event.type === 'click' && control.tagName !== 'BUTTON')) return;
        history.push({at: new Date().toISOString(), action: event.type, control: control.id || control.name || control.textContent.trim(),
          value: control.type === 'checkbox' || control.type === 'radio' ? {value: control.value, checked: control.checked} : control.value});
      };
      main.addEventListener('change', observe); main.addEventListener('click', observe);
      root.NEAI_LAB_EXPORT = {record};
      return {record};
    }
  };
})(globalThis);
