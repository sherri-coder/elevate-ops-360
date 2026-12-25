// Single source for the Services sub-menu. Edit MENUS to add or rename a page.
(function () {
  var AL = ['/solutions/real-estate/agentlink-nexus/', 'AgentLink + Nexus'];
  var CS = ['/solutions/custom-software-development/', 'Custom Software Development'];
  var MENUS = { '/solutions/real-estate/': [AL, CS], '/solutions/business/': [CS], '#solutions': [AL, CS] };
  var nav = document.getElementById('primary-nav');
  if (!nav) return;
  var open = function (li, on) {
    li.classList.toggle('open', on);
    li.querySelector('.sub-btn').setAttribute('aria-expanded', on);
  };
  Object.keys(MENUS).forEach(function (href, i) {
    var link = nav.querySelector('li > a[href="' + href + '"]');
    if (!link) return;
    var li = link.parentNode, btn = document.createElement('button'), ul = document.createElement('ul');
    li.classList.add('has-sub');
    btn.type = 'button'; btn.className = 'sub-btn'; btn.innerHTML = '&#9662;';
    btn.setAttribute('aria-label', 'Show ' + link.textContent + ' services');
    btn.setAttribute('aria-expanded', 'false');
    ul.className = 'sub-menu'; ul.id = 'sub-' + i; btn.setAttribute('aria-controls', ul.id);
    MENUS[href].forEach(function (item) {
      var row = document.createElement('li'), a = document.createElement('a');
      a.href = item[0]; a.textContent = item[1]; row.appendChild(a); ul.appendChild(row);
    });
    li.appendChild(btn); li.appendChild(ul);
    btn.addEventListener('click', function () { open(li, !li.classList.contains('open')); });
    li.addEventListener('focusout', function (e) { if (!li.contains(e.relatedTarget)) open(li, false); });
    li.addEventListener('keydown', function (e) { if (e.key === 'Escape') { open(li, false); btn.focus(); } });
  });
})();
