/* Shared header behaviour: mobile menu, Solutions disclosure, click-tracking hooks. No third-party code. */
(function () {
  'use strict';
  var menuBtn = document.getElementById('eo-menu-btn');
  var nav = document.getElementById('eo-links');
  var dropBtn = document.getElementById('eo-drop-btn');
  var drop = document.getElementById('eo-drop');

  function setMenu(open) {
    if (!menuBtn || !nav) return;
    nav.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    menuBtn.textContent = open ? 'Close' : 'Menu';
  }
  function setDrop(open) {
    if (!dropBtn || !drop) return;
    drop.classList.toggle('open', open);
    dropBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (menuBtn) menuBtn.addEventListener('click', function () { setMenu(!nav.classList.contains('open')); });
  if (dropBtn) dropBtn.addEventListener('click', function (e) { e.stopPropagation(); setDrop(!drop.classList.contains('open')); });
  document.addEventListener('click', function (e) {
    if (drop && drop.classList.contains('open') && !drop.contains(e.target)) setDrop(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (drop && drop.classList.contains('open')) { setDrop(false); if (dropBtn) dropBtn.focus(); }
    else if (nav && nav.classList.contains('open')) { setMenu(false); if (menuBtn) menuBtn.focus(); }
  });
  /* Close the dropdown when focus leaves it (keyboard users tabbing on). */
  if (drop) drop.addEventListener('focusout', function (e) {
    if (!drop.contains(e.relatedTarget) && e.relatedTarget !== dropBtn) setDrop(false);
  });

  /* Conversion hooks: every [data-track] link fires 'eo360:cta' so analytics can be added later without page edits. */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-track]');
    if (!a) return;
    document.dispatchEvent(new CustomEvent('eo360:cta', { detail: { name: a.getAttribute('data-track'), href: a.href } }));
  });
})();
