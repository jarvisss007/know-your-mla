/* Gandaberunda shared header, page top and footer for the pages outside the home page.
   Moves the page's own title, intro and language switch; changes no words on the page. */
(function () {
  if (document.querySelector('.gbnav') || document.querySelector('.mast')) return;
  var MARK = '<svg aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><g fill="none" stroke="#f2b705" stroke-width="7" stroke-linecap="round"><path d="M57 58 C50 50 42 42 34 31"/><path d="M63 58 C70 50 78 42 86 31"/></g><path fill="#c21f30" d="M54 64 C42 58 26 58 10 70 C24 70 36 74 51 84 Z"/><path fill="#c21f30" d="M66 64 C78 58 94 58 110 70 C96 70 84 74 69 84 Z"/><path fill="#c21f30" d="M60 52 C73 60 77 76 60 102 C43 76 47 60 60 52 Z"/><path fill="#f2b705" d="M53 99 L60 113 L67 99 L60 104 Z"/><circle cx="32" cy="27" r="8" fill="#f2b705"/><circle cx="88" cy="27" r="8" fill="#f2b705"/><path fill="#f2b705" d="M25 23 L14 27.5 L25 31 Z"/><path fill="#f2b705" d="M95 23 L106 27.5 L95 31 Z"/><circle cx="30" cy="25.5" r="1.8" fill="#161a22"/><circle cx="90" cy="25.5" r="1.8" fill="#161a22"/></svg>';
  var LINKS = [
    ['index.html#find', 'Find your MLA', 'ನಿಮ್ಮ ಶಾಸಕರು'],
    ['members.html', 'MLCs and MPs', 'ಪರಿಷತ್ ಸದಸ್ಯರು ಮತ್ತು ಸಂಸದರು'],
    ['guide.html', 'How Karnataka works', 'ಕರ್ನಾಟಕ ಹೇಗೆ ನಡೆಯುತ್ತದೆ'],
    ['money.html', 'What if?', 'ಹೀಗಾಗಿದ್ದರೆ?'],
    ['works.html', 'Works check', 'ಕಾಮಗಾರಿ ಪರಿಶೀಲನೆ'],
    ['record.html', 'On the record', 'ಅಧಿಕೃತ ದಾಖಲೆ'],
    ['farmers.html', 'Farmers', 'ರೈತರು'],
    ['rti.html', 'File an RTI', 'ಮಾಹಿತಿ ಹಕ್ಕು'],
    ['findings.html', 'What we checked', 'ನಾವು ಪರಿಶೀಲಿಸಿದ್ದು']
  ];
  var BASE = /\/reports\//.test(location.pathname) ? '../' : '';
  var here = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
  function link(l) {
    return '<a href="' + BASE + l[0] + '"' + (l[0].toLowerCase() === here ? ' class="cur" aria-current="page"' : '') +
      ' data-en="' + l[1] + '" data-knl="' + l[2] + '">' + l[1] + '</a>';
  }

  // Header
  var nav = document.createElement('nav');
  nav.className = 'gbnav';
  nav.setAttribute('aria-label', 'Site');
  nav.innerHTML = '<div class="gbnav-in"><a class="gbbrand" href="' + (BASE || './') + '">' + MARK + '<span>Gandaberunda</span></a>' +
    '<button type="button" class="gbmenu" aria-expanded="false" data-en="Menu" data-knl="ಮೆನು">Menu</button>' +
    '<div class="gblinks">' + LINKS.map(link).join('') + '</div><div class="gbtools"></div></div>';
  document.body.insertBefore(nav, document.body.firstChild);
  var menu = nav.querySelector('.gbmenu');
  menu.addEventListener('click', function () {
    var open = nav.classList.toggle('open');
    menu.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  // The page's own language switch moves into the header (its listeners move with it)
  var lang = document.querySelector('div.lang, button.lang, button#lang');
  if (lang && !nav.contains(lang)) nav.querySelector('.gbtools').appendChild(lang);

  // Page top: wrap the page's own title block in the dark band
  var h1 = document.querySelector('h1');
  if (h1) {
    var block = h1.closest('.top') || h1;
    var box = block.parentElement;
    var hero = document.createElement('div');
    hero.className = 'gbhero';
    var first = block, prev = block.previousElementSibling;
    if (prev && prev.matches('.kick, .eyebrow')) first = prev;
    box.insertBefore(hero, first);
    var n = first, stop = false;
    while (n && !stop) {
      var next = n.nextElementSibling;
      if (n === block) { hero.appendChild(n); if (!(next && next.matches('.lede'))) stop = true; }
      else if (n.matches('.kick, .eyebrow, .lede')) { hero.appendChild(n); if (n.matches('.lede')) stop = true; }
      else stop = true;
      n = next;
    }
    // Old header rows that now hold nothing visible
    Array.prototype.forEach.call(box.children, function (c) {
      if (c !== hero && c.matches('header.top, .top') && !c.querySelector('h1') && !c.querySelector('button, input, select')) c.classList.add('gbhid');
    });
    box.classList.add('gb-top-flush');
  }

  // Section headings
  Array.prototype.forEach.call(document.querySelectorAll('h2'), function (h) {
    var p = h.parentElement;
    if (p && p.matches('.wrap, main, section, body') && !h.closest('.gbhero')) h.classList.add('gbh2');
  });

  // Footer
  var foot = document.createElement('footer');
  foot.className = 'gbfoot';
  foot.innerHTML = '<div class="gbfoot-in"><div class="cols">' +
    '<div><h4 data-en="People" data-knl="ಜನಪ್ರತಿನಿಧಿಗಳು">People</h4>' + [LINKS[0], LINKS[1], ['index.html#record', 'On the record', 'ದಾಖಲೆಯಲ್ಲಿ']].map(link).join('') + '</div>' +
    '<div><h4 data-en="Money" data-knl="ಹಣ">Money</h4>' + [LINKS[2], LINKS[3], ['index.html#state', 'State of the state', 'ರಾಜ್ಯದ ಸ್ಥಿತಿ']].map(link).join('') + '</div>' +
    '<div><h4 data-en="Take part" data-knl="ಭಾಗವಹಿಸಿ">Take part</h4>' + [LINKS[5], LINKS[4], ['index.html#join', 'Send what you saw', 'ನೀವು ಕಂಡದ್ದನ್ನು ಕಳುಹಿಸಿ']].map(link).join('') + '</div>' +
    '<div><h4 data-en="About" data-knl="ನಮ್ಮ ಬಗ್ಗೆ">About</h4>' + [LINKS[6], ['index.html#about', 'How we work', 'ನಮ್ಮ ಕೆಲಸದ ರೀತಿ']].map(link).join('') + '</div>' +
    '</div><p class="note" data-en="Every figure on this site comes from a public record and links to it. Nothing here says anyone did wrong unless a court or an official finding says so." data-knl="ಈ ತಾಣದ ಪ್ರತಿ ಅಂಕಿಯೂ ಸಾರ್ವಜನಿಕ ದಾಖಲೆಯಿಂದ ಬಂದದ್ದು ಮತ್ತು ಅದಕ್ಕೆ ಕೊಂಡಿ ಇದೆ. ನ್ಯಾಯಾಲಯ ಅಥವಾ ಅಧಿಕೃತ ತೀರ್ಮಾನ ಹೇಳದ ಹೊರತು ಯಾರೂ ತಪ್ಪು ಮಾಡಿದ್ದಾರೆ ಎಂದು ಇಲ್ಲಿ ಹೇಳುವುದಿಲ್ಲ.">Every figure on this site comes from a public record and links to it. Nothing here says anyone did wrong unless a court or an official finding says so.</p></div>';
  document.body.appendChild(foot);

  // Header and footer labels follow the page's language (read from the page title, whichever switch the page uses)
  function sync() {
    var kn = h1 ? /[ಀ-೿]/.test(h1.textContent) : document.documentElement.lang === 'kn';
    Array.prototype.forEach.call(document.querySelectorAll('.gbnav [data-en], .gbfoot [data-en]'), function (e) {
      e.textContent = kn ? e.getAttribute('data-knl') : e.getAttribute('data-en');
    });
  }
  sync();
  if (lang) lang.addEventListener('click', function () { setTimeout(sync, 0); setTimeout(sync, 120); });
})();
