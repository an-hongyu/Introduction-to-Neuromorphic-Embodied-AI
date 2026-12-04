'use strict';
const assert = require('node:assert/strict');
const { mount, validateEntries } = require('../assets/book-session-nav.js');
const ORIGIN = 'https://neuromorphic-private-chapter.hongyu-an-8214.chatgpt.site';
const BASE = '/Introduction-to-Neuromorphic-Embodied-AI';
const ENTRY = { title: 'Owner research chapter', href: 'https://an-hongyu.github.io' + BASE + '/chapters/protected-study/' };

// A small DOM/timer harness tests authorization behavior without a live login
// or credentials. Production account enforcement remains the hosted Site gate.
class Element {
  constructor(tag) {
    this.tagName = tag.toUpperCase(); this.children = []; this.parentNode = null;
    this.attributes = {}; this.className = ''; this.textContent = '';
    if (tag === 'iframe') this.contentWindow = {};
  }
  setAttribute(key, value) { this.attributes[key] = String(value); }
  removeAttribute(key) { delete this.attributes[key]; }
  get nextSibling() { if (!this.parentNode) return null; return this.parentNode.children[this.parentNode.children.indexOf(this) + 1] || null; }
  appendChild(node) { return this.insertBefore(node, null); }
  insertBefore(node, before) {
    if (node === before) return node;
    node.remove();
    const i = before ? this.children.indexOf(before) : this.children.length;
    assert.ok(i >= 0, 'Reference node belongs to the insertion parent');
    this.children.splice(i, 0, node); node.parentNode = this; return node;
  }
  remove() { if (this.parentNode) { const siblings = this.parentNode.children; siblings.splice(siblings.indexOf(this), 1); this.parentNode = null; } }
  matches(selector) {
    if (selector.startsWith('.')) return this.className.split(' ').includes(selector.slice(1));
    if (selector === '[data-state]') return Object.hasOwn(this.attributes, 'data-state');
    if (selector === '[data-book-owner-entry]') return Object.hasOwn(this.attributes, 'data-book-owner-entry');
    if (selector.startsWith('[title=')) return this.title === selector.slice(8, -2);
    if (selector.startsWith('a[href=')) return this.tagName === 'A' && this.href === selector.slice(8, -2);
    return false;
  }
  querySelectorAll(selector) {
    const selectors = selector.split(',').map(s => s.trim());
    const found = [];
    function visit(node) { for (const child of node.children) { if (selectors.some(s => child.matches(s))) found.push(child); visit(child); } }
    visit(this); return found;
  }
  querySelector(selector) { return this.querySelectorAll(selector)[0] || null; }
  closest(selector) { for (let el = this; el; el = el.parentNode) if (el.matches(selector)) return el; return null; }
}

function harness() {
  let now = 1000, serial = 0, timerId = 0;
  const timers = new Map(), windowEvents = new Map(), documentEvents = new Map(), microtasks = [];
  const doc = { body: new Element('body'), hidden: false,
    createElement: tag => new Element(tag),
    querySelectorAll: selector => doc.body.querySelectorAll(selector),
    addEventListener: (key, fn) => documentEvents.set(key, fn),
    removeEventListener: key => documentEvents.delete(key) };
  const win = { location: { pathname: BASE + '/chapters/protected-study/' }, Date: { now: () => now },
    crypto: { randomUUID: () => 'test-probe-' + (++serial).toString().padStart(20, '0') },
    addEventListener: (key, fn) => windowEvents.set(key, fn),
    removeEventListener: key => windowEvents.delete(key),
    setTimeout(fn, ms) { timers.set(++timerId, { fn, at: now + ms }); return timerId; },
    clearTimeout: id => timers.delete(id),
    queueMicrotask: fn => microtasks.push(fn),
    MutationObserver: class {
      constructor(fn) { this.fn = fn; win.observer = this; }
      observe() {} disconnect() { this.fn = () => {}; }
    }
  };
  win.parent = win;
  const addNav = (expanded = true) => {
    const nav = doc.body.appendChild(new Element('nav')); nav.className = 'myst-primary-sidebar-toc';
    const toc = nav.appendChild(new Element('div')); toc.className = 'myst-toc';
    const group = toc.appendChild(new Element('div')); group.setAttribute('data-state', expanded ? 'open' : 'closed');
    const label = group.appendChild(new Element('div')); label.title = 'Encoding, Sensing, and Embodied Learning';
    const previous = expanded ? group.appendChild(new Element('a')) : null;
    if (previous) previous.href = BASE + '/chapters/associative-learning-robot';
    const labs = toc.appendChild(new Element('div')); labs.setAttribute('data-state', 'closed');
    const labsTitle = labs.appendChild(new Element('div')); labsTitle.title = 'Computational Laboratories';
    return { nav, toc, group, previous, labs };
  };
  const firstNav = addNav();
  const controller = mount(win, doc);
  const probe = doc.body.children.find(node => node.tagName === 'IFRAME');
  const nonce = () => new URL(probe.src).searchParams.get('nonce');
  const send = (changes = {}) => windowEvents.get('message')({ origin: ORIGIN, source: probe.contentWindow,
    data: { type: 'book-owner:navigation', nonce: nonce(), entries: [ENTRY] }, ...changes });
  const links = () => doc.querySelectorAll('[data-book-owner-entry]');
  const flush = () => { let count = 0; while (microtasks.length) { assert.ok(count++ < 100); microtasks.shift()(); } };
  const tick = ms => {
    const until = now + ms;
    while (true) {
      const due = [...timers.entries()].filter(([, t]) => t.at <= until).sort((a, b) => a[1].at - b[1].at)[0];
      if (!due) break;
      now = due[1].at; timers.delete(due[0]); due[1].fn(); flush();
    }
    now = until;
  };
  return { win, doc, firstNav, addNav, controller, probe, nonce, send, links, flush, tick, windowEvents, documentEvents };
}

assert.deepEqual(validateEntries([ENTRY]), [ENTRY]);
for (const href of ['javascript:alert(1)', 'https://evil.example' + BASE + '/chapters/study/',
  'https://an-hongyu.github.io' + BASE + '/chapters/study/?admin=1',
  'https://an-hongyu.github.io' + BASE + '/chapters/study/#owner',
  'https://user:password@an-hongyu.github.io' + BASE + '/chapters/study/',
  'https://an-hongyu.github.io/other-book/chapters/study/']) {
  assert.equal(validateEntries([{ ...ENTRY, href }]), null);
}
assert.equal(validateEntries([ENTRY, ENTRY]), null);
assert.equal(validateEntries([{ ...ENTRY, title: ' '.repeat(20) }]), null);
assert.equal(validateEntries([{ ...ENTRY, title: 'x'.repeat(181) }]), null);

const h = harness();
assert.equal(h.links().length, 0, 'No entry before hosted authorization');
assert.equal(h.probe.hidden, true);
assert.equal(h.probe.referrerPolicy, 'strict-origin-when-cross-origin');
for (const changes of [{ origin: 'https://evil.example' }, { source: {} },
  { data: { type: 'book-owner:navigation', nonce: 'stale', entries: [ENTRY] } },
  { data: { type: 'other-event', nonce: h.nonce(), entries: [ENTRY] } },
  { data: { type: 'book-owner:navigation', nonce: h.nonce(), entries: [{ ...ENTRY, href: 'javascript:alert(1)' }] } }]) {
  h.send(changes); assert.equal(h.links().length, 0);
}
h.send();
assert.equal(h.links().length, 1);
assert.equal(h.firstNav.previous.nextSibling, h.links()[0], 'Entry follows Chapter 9');
assert.equal(h.links()[0].textContent, ENTRY.title);
assert.equal(h.links()[0].attributes['aria-current'], 'page');

// Sidebar replacement / collapsed folder after SPA navigation still keeps the
// current authorized entry in the book, without modifying server-rendered TOC.
h.firstNav.nav.remove();
const collapsed = h.addNav(false);
h.win.observer.fn(); h.flush();
assert.equal(h.links().length, 1);
assert.equal(h.links()[0].nextSibling, collapsed.labs);
h.win.observer.fn(); h.flush();
assert.equal(h.links().length, 1, 'Mutation callbacks do not duplicate entries');

const initialNonce = h.nonce();
h.tick(45000);
assert.notEqual(h.nonce(), initialNonce, 'Renewal navigates through the gate with a fresh nonce');
assert.equal(h.links().length, 1, 'Previously validated entry lasts only until its deadline');
h.send({ data: { type: 'book-owner:navigation', nonce: initialNonce, entries: [ENTRY] } });
h.tick(15000);
assert.equal(h.links().length, 0, 'No new gate response means authorization expires');
h.send();
assert.equal(h.links().length, 0, 'An expired pending probe cannot restore navigation');
h.windowEvents.get('focus')(); h.send();
assert.equal(h.links().length, 1, 'A newly requested gate response can restore navigation');
// Replays on the consumed current challenge must not extend its lifetime.
h.tick(30000); h.send(); h.tick(30000);
assert.equal(h.links().length, 0);

h.windowEvents.get('focus')(); h.send();
assert.equal(h.links().length, 1);
h.doc.hidden = true; h.documentEvents.get('visibilitychange')();
assert.equal(h.links().length, 0, 'Backgrounding removes private metadata from the visible DOM');
h.send(); assert.equal(h.links().length, 0);
h.doc.hidden = false; h.documentEvents.get('visibilitychange')();
assert.equal(h.links().length, 0, 'Returning requires a new response');
h.send(); assert.equal(h.links().length, 1);
h.windowEvents.get('pagehide')(); assert.equal(h.links().length, 0);
h.windowEvents.get('pageshow')(); h.send(); assert.equal(h.links().length, 1);
h.controller.dispose();
assert.equal(h.links().length, 0);
assert.equal(h.probe.parentNode, null);
assert.equal(h.windowEvents.size, 0);
assert.equal(h.documentEvents.size, 0);

console.log('Account navigation passed: fail-closed origin/source/nonce checks, safe links, expiry, revalidation, and SPA sidebar changes.');
