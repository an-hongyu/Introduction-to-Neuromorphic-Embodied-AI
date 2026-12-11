/* Portable, local-only experiment records shared by the textbook labs. */
(function (root, factory) {
  const api = factory(root);
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.NEAIExperimentExport = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function (root) {
  'use strict';
  const repository = 'https://github.com/an-hongyu/Introduction-to-Neuromorphic-Embodied-AI';
  function normalize(value) {
    if (value === undefined || value === null) return null;
    if (typeof value === 'number') return Number.isFinite(value) ? value : null;
    if (value instanceof Date) return value.toISOString();
    if (Array.isArray(value) || ArrayBuffer.isView(value)) return Array.from(value, normalize);
    if (typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, normalize(item)]));
    if (typeof value === 'bigint') return String(value);
    return value;
  }
  function makeRecord({experiment, provenance = {}, configuration = {}, protocol = {}, state = {}, results = {}, limitations = []}) {
    if (!experiment || !experiment.id || !experiment.title || !experiment.kind) throw new Error('An experiment id, title, and kind are required.');
    const build = root.NEAI_BUILD || {};
    return normalize({
      schema: 'neai.experiment.v1', exported_at: new Date().toISOString(), experiment,
      provenance: {
        book: 'Introduction to Neuromorphic Embodied AI', repository,
        source_url: root.location ? root.location.href : null,
        source_commit: build.source_commit || null, build_time: build.built_at || null,
        source_dirty: build.dirty === undefined ? null : build.dirty,
        ...provenance
      },
      configuration, protocol, state, results, limitations
    });
  }
  function download(record, filename = 'experiment.json') {
    if (!root.document || !root.URL || !root.Blob) throw new Error('Downloading requires a browser.');
    const blob = new root.Blob([JSON.stringify(normalize(record), null, 2) + '\n'], {type: 'application/json'});
    const url = root.URL.createObjectURL(blob);
    const anchor = root.document.createElement('a');
    anchor.href = url; anchor.download = filename.endsWith('.json') ? filename : filename + '.json';
    root.document.body.appendChild(anchor); anchor.click(); anchor.remove();
    root.setTimeout(() => root.URL.revokeObjectURL(url), 1000);
    return record;
  }
  return {makeRecord, download, normalize};
});
