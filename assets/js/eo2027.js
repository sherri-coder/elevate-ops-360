/* Shared header behaviour: mobile menu, dropdown disclosures, click-tracking hooks. No third-party code. */
(function () {
  'use strict';
  var menuBtn = document.getElementById('eo-menu-btn');
  var nav = document.getElementById('eo-links');
  var dropBtns = [].slice.call(document.querySelectorAll('.eo-drop-btn'));

  function setMenu(open) {
    if (!menuBtn || !nav) return;
    nav.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    menuBtn.textContent = open ? 'Close' : 'Menu';
  }
  function dropOf(btn) { return document.getElementById(btn.getAttribute('aria-controls')); }
  function setDrop(btn, open) {
    var d = dropOf(btn); if (!d) return;
    d.classList.toggle('open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  function closeAll(except) { dropBtns.forEach(function (b) { if (b !== except) setDrop(b, false); }); }
  function anyOpen() { return dropBtns.filter(function (b) { return b.getAttribute('aria-expanded') === 'true'; })[0]; }

  if (menuBtn) menuBtn.addEventListener('click', function () { setMenu(!nav.classList.contains('open')); });
  dropBtns.forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = btn.getAttribute('aria-expanded') !== 'true';
      closeAll(btn); setDrop(btn, open);
    });
    var d = dropOf(btn);
    if (d) d.addEventListener('focusout', function (e) {
      if (!d.contains(e.relatedTarget) && e.relatedTarget !== btn) setDrop(btn, false);
    });
  });
  document.addEventListener('click', function (e) {
    var open = anyOpen();
    if (open && !dropOf(open).contains(e.target)) closeAll(null);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var open = anyOpen();
    if (open) { setDrop(open, false); open.focus(); }
    else if (nav && nav.classList.contains('open')) { setMenu(false); if (menuBtn) menuBtn.focus(); }
  });

  /* Conversion hooks: every [data-track] link fires 'eo360:cta' so analytics can be added later without page edits. */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-track]');
    if (!a) return;
    document.dispatchEvent(new CustomEvent('eo360:cta', { detail: { name: a.getAttribute('data-track'), href: a.href } }));
  });
})();
