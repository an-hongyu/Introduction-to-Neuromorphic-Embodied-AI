/* Optional account-authorized navigation. Chapter content has its own server gate. */
(function (factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else api.mount(window, document);
}(function () {
  'use strict';
  const PRIVATE_ORIGIN = 'https://neuromorphic-private-chapter.hongyu-an-8214.chatgpt.site';
  const BOOK_ORIGIN = 'https://an-hongyu.github.io';
  const BASE = '/Introduction-to-Neuromorphic-Embodied-AI';
  const ENTRY_ATTRIBUTE = 'data-book-owner-entry';
  const TTL = 60000;
  const RENEW = 45000;
  const LINK_CLASS = 'block break-words focus:outline outline-myst-focus-outline outline-2 rounded myst-toc-item p-2 my-1 rounded-lg hover:bg-myst-surface';

  function validateEntries(entries) {
    if (!Array.isArray(entries) || entries.length !== 1) return null;
    const entry = entries[0];
    if (!entry || typeof entry.title !== 'string' || typeof entry.href !== 'string') return null;
    const title = entry.title.trim();
    if (!title || title.length > 180) return null;
    let url;
    try { url = new URL(entry.href); } catch (_) { return null; }
    if (url.origin !== BOOK_ORIGIN || url.username || url.password || url.search || url.hash) return null;
    if (!new RegExp('^' + BASE + '/chapters/[a-z0-9-]+/?$').test(url.pathname)) return null;
    return [{ title, href: url.href }];
  }

  function mount(win, doc) {
    // Static embeds and hidden/background documents must not start nested probes.
    if (win.parent !== win || !doc.body) return null;
    let entries = null;
    let nonce = '';
    let deadline = 0;
    let renewal = null;
    let expiry = null;
    let lastProbe = -Infinity;
    let renderQueued = false;
    let disposed = false;
    const probe = doc.createElement('iframe');
    probe.hidden = true;
    probe.title = 'Account navigation verification';
    probe.setAttribute('aria-hidden', 'true');
    probe.tabIndex = -1;
    probe.referrerPolicy = 'strict-origin-when-cross-origin';
    doc.body.appendChild(probe);

    function removeEntries() {
      doc.querySelectorAll('[' + ENTRY_ATTRIBUTE + ']').forEach(node => node.remove());
    }

    function clearAuthorization() {
      nonce = '';
      entries = null;
      deadline = 0;
      win.clearTimeout(renewal);
      win.clearTimeout(expiry);
      removeEntries();
    }

    function render() {
      if (!entries || doc.hidden || win.Date.now() >= deadline) {
        removeEntries();
        return;
      }
      doc.querySelectorAll('.myst-primary-sidebar-toc').forEach(nav => {
        const toc = nav.querySelector('.myst-toc') || nav;
        // The protected chapter may now appear in the static Research TOC.
        // Do not inject a duplicate account-only entry in that case.
        if (toc.querySelector('a[href="' + BASE + '/chapters/lif-probability-multiplication"], a[href="' + BASE + '/chapters/lif-probability-multiplication/"]')) {
          nav.querySelectorAll('[' + ENTRY_ATTRIBUTE + ']').forEach(node => node.remove());
          return;
        }
        const previous = nav.querySelector('a[href="' + BASE + '/chapters/associative-learning-robot"], a[href="' + BASE + '/chapters/associative-learning-robot/"]');
        // The folder's children may be unmounted while collapsed. In that case
        // retain an accessible owner entry immediately before the lab group.
        const labsTitle = toc.querySelector('[title="Computational Laboratories"]');
        const labs = labsTitle && labsTitle.closest('[data-state]');
        const parent = previous ? previous.parentNode : toc;
        const before = previous ? previous.nextSibling : labs;
        let link = nav.querySelector('[' + ENTRY_ATTRIBUTE + ']');
        if (!link) {
          link = doc.createElement('a');
          link.setAttribute(ENTRY_ATTRIBUTE, '');
          link.className = LINK_CLASS;
        }
        if (link.textContent !== entries[0].title) link.textContent = entries[0].title;
        if (link.href !== entries[0].href) link.href = entries[0].href;
        if (link.title !== entries[0].title) link.title = entries[0].title;
        if (link.parentNode !== parent || (before && before !== link && link.nextSibling !== before)) {
          parent.insertBefore(link, before && before.parentNode === parent ? before : null);
        }
        const active = new URL(link.href).pathname.replace(/\/$/, '') === win.location.pathname.replace(/\/$/, '');
        if (active) {
          link.setAttribute('aria-current', 'page');
          link.className = LINK_CLASS + ' myst-toc-item-exact bg-myst-active-bg active';
        } else {
          link.removeAttribute('aria-current');
          link.className = LINK_CLASS;
        }
      });
    }

    function queueRender() {
      if (renderQueued || disposed) return;
      renderQueued = true;
      win.queueMicrotask(() => { renderQueued = false; if (!disposed) render(); });
    }

    function requestProbe(force) {
      if (disposed || doc.hidden) return;
      const now = win.Date.now();
      if (now - lastProbe < 500 && nonce) return;
      lastProbe = now;
      if (force) clearAuthorization();
      // A fresh navigation reaches the hosted account gate again. A message
      // from an old loaded frame cannot extend authorization indefinitely.
      nonce = win.crypto.randomUUID();
      probe.src = PRIVATE_ORIGIN + '/book-navigation.html?nonce=' + encodeURIComponent(nonce);
    }

    function onMessage(event) {
      const data = event.data;
      if (disposed || doc.hidden || event.origin !== PRIVATE_ORIGIN || event.source !== probe.contentWindow) return;
      if (!data || data.type !== 'book-owner:navigation' || !nonce || data.nonce !== nonce) return;
      const valid = validateEntries(data.entries);
      if (!valid) return;
      // Consume this challenge once. Heartbeats/replays from the same loaded
      // document cannot renew the deadline without a new server-gated request.
      nonce = '';
      entries = valid;
      deadline = win.Date.now() + TTL;
      win.clearTimeout(renewal);
      win.clearTimeout(expiry);
      renewal = win.setTimeout(() => requestProbe(false), RENEW);
      expiry = win.setTimeout(clearAuthorization, TTL);
      render();
    }

    function onVisibility() {
      if (doc.hidden) { nonce = ''; clearAuthorization(); }
      else requestProbe(true);
    }
    function onResume() { requestProbe(true); }
    function onPageHide() { nonce = ''; clearAuthorization(); }
    const observer = new win.MutationObserver(queueRender);
    observer.observe(doc.body, { childList: true, subtree: true });
    win.addEventListener('message', onMessage);
    win.addEventListener('focus', onResume);
    win.addEventListener('pageshow', onResume);
    win.addEventListener('popstate', queueRender);
    win.addEventListener('pagehide', onPageHide);
    doc.addEventListener('visibilitychange', onVisibility);
    requestProbe(true);

    return {
      dispose() {
        disposed = true;
        nonce = '';
        clearAuthorization();
        observer.disconnect();
        win.removeEventListener('message', onMessage);
        win.removeEventListener('focus', onResume);
        win.removeEventListener('pageshow', onResume);
        win.removeEventListener('popstate', queueRender);
        win.removeEventListener('pagehide', onPageHide);
        doc.removeEventListener('visibilitychange', onVisibility);
        probe.remove();
      }
    };
  }
  return { mount, validateEntries };
}));
