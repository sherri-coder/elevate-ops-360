/* Marblism page behaviours. Two independent, data-driven components.
   1) Webinar promo: any element with [data-promo="webinar"] is filled from /marblism/promo.json and shown only
      while it is enabled and not past "showUntil". To remove the promo everywhere: set "enabled": false (or delete the file).
   2) Video showcase: [data-video-showcase] is filled from /marblism/videos.json. With no videos the whole section stays hidden,
      so no empty or broken players are ever published. */
(function () {
  'use strict';
  var CATS = {
    employee: 'Employee demos', 'real-estate': 'Real estate workflows', crm: 'CRM demos',
    team: 'Team collaboration', productivity: 'Business productivity', nexus: 'Nexus-powered workflows'
  };

  function getJSON(url) {
    return fetch(url, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error(url); return r.json(); });
  }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function safeUrl(u) { return typeof u === 'string' && /^(https:\/\/|\/)/.test(u) ? u : ''; }

  /* ---------- Webinar promo ---------- */
  function initPromo() {
    var slots = document.querySelectorAll('[data-promo="webinar"]');
    if (!slots.length) return;
    getJSON('/marblism/promo.json').then(function (c) {
      if (!c || !c.enabled || !c.date) return;
      var end = new Date((c.showUntil || c.date) + 'T23:59:59-05:00');
      if (isNaN(end) || new Date() > end) return;
      var when = new Date(c.date + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });
      slots.forEach(function (slot) {
        var bar = el('div', 'promo-bar');
        var msg = el('span');
        msg.appendChild(el('b', null, (c.label || 'Live event') + ': '));
        msg.appendChild(document.createTextNode((c.title || '') + ', ' + when + (c.timeText ? ', ' + c.timeText : '')));
        bar.appendChild(msg);
        var href = c.cta && safeUrl(c.cta.href);
        if (href) {
          var a = el('a', 'btn btn-gold btn-sm', c.cta.text || 'Learn more');
          a.href = href; a.setAttribute('data-track', 'webinar-promo');
          if (/^https:\/\/(?!(www\.)?elevateops360\.com)/.test(href)) { a.target = '_blank'; a.rel = 'noopener'; }
          bar.appendChild(a);
        }
        slot.appendChild(bar);
        slot.classList.add('on');
      });
    }).catch(function () { /* stay hidden */ });
  }

  /* ---------- Video showcase ---------- */
  function playerFor(v) {
    var frame = el('div', 'vs-frame');
    if (v.src && safeUrl(v.src)) {
      var vid = document.createElement('video');
      vid.controls = true; vid.preload = 'none'; vid.playsInline = true;
      vid.setAttribute('aria-label', v.title);
      if (v.poster && safeUrl(v.poster)) vid.poster = v.poster;
      var s = document.createElement('source'); s.src = v.src; s.type = 'video/mp4'; vid.appendChild(s);
      if (v.captions && safeUrl(v.captions)) {
        var t = document.createElement('track'); t.kind = 'captions'; t.src = v.captions; t.srclang = 'en'; t.label = 'English'; vid.appendChild(t);
      }
      frame.appendChild(vid);
    } else if (v.youtube && /^[\w-]{6,20}$/.test(v.youtube)) {
      /* Click-to-load facade: no third-party requests until the visitor presses play. */
      var b = document.createElement('button'); b.type = 'button'; b.className = 'vs-poster';
      b.setAttribute('aria-label', 'Play video: ' + v.title);
      b.style.backgroundImage = 'url(https://i.ytimg.com/vi/' + v.youtube + '/hqdefault.jpg)';
      b.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-play"/></svg>';
      b.addEventListener('click', function () {
        var f = document.createElement('iframe');
        f.src = 'https://www.youtube-nocookie.com/embed/' + v.youtube + '?autoplay=1&rel=0';
        f.title = v.title; f.allow = 'autoplay; encrypted-media; picture-in-picture'; f.allowFullscreen = true; f.loading = 'lazy';
        frame.replaceChild(f, b); f.focus();
      });
      frame.appendChild(b);
    } else { return null; }
    return frame;
  }

  function initVideos() {
    var root = document.querySelector('[data-video-showcase]');
    if (!root) return;
    getJSON('/marblism/videos.json').then(function (data) {
      var list = (data && data.videos || []).filter(function (v) { return v && v.title && (v.src || v.youtube); });
      if (!list.length) return;
      var grid = root.querySelector('.vs-grid'), filters = root.querySelector('.vs-filters');
      var cards = [];
      list.forEach(function (v) {
        var frame = playerFor(v); if (!frame) return;
        var card = el('li', 'vs-card'); card.dataset.cat = v.category || 'employee';
        card.appendChild(frame);
        var body = el('div', 'vs-body'); body.appendChild(el('h3', null, v.title));
        if (v.description) body.appendChild(el('p', null, v.description));
        card.appendChild(body); grid.appendChild(card); cards.push(card);
      });
      if (!cards.length) return;
      var used = []; cards.forEach(function (c) { if (used.indexOf(c.dataset.cat) < 0) used.push(c.dataset.cat); });
      if (used.length > 1) {
        var all = [['all', 'All videos']].concat(used.map(function (k) { return [k, CATS[k] || k]; }));
        all.forEach(function (p, i) {
          var li = document.createElement('li'), b = el('button', null, p[1]); b.type = 'button';
          b.setAttribute('aria-pressed', i === 0 ? 'true' : 'false');
          b.addEventListener('click', function () {
            filters.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
            cards.forEach(function (c) { c.hidden = !(p[0] === 'all' || c.dataset.cat === p[0]); });
          });
          li.appendChild(b); filters.appendChild(li);
        });
      } else { filters.remove(); }
      root.hidden = false;
      document.querySelectorAll('[data-needs-videos]').forEach(function (n) { n.hidden = false; });
    }).catch(function () { /* stay hidden */ });
  }

  /* ---------- Click tracking hooks ----------
     The site has no analytics installed yet. Every conversion link carries data-track="..." and fires a
     'eo360:cta' event, so any analytics tool added later can listen without further page edits. */
  function initTracking() {
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-track]');
      if (!a) return;
      document.dispatchEvent(new CustomEvent('eo360:cta', { detail: { name: a.getAttribute('data-track'), href: a.href } }));
    });
  }

  function init() { initPromo(); initVideos(); initTracking(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
