// Three small things, none of them needed to read the site:
//   1. a shared map style link (/?mapstyle=...) gets a panel that says what it is,
//   2. the style picker on the Map styles page swaps the screenshot,
//   3. the list of maps can be narrowed by typing.

(function () {
  'use strict';

  // ---- 1. A shared map style -------------------------------------------------
  // The link carries the whole style: JSON, deflated, then base64url. Nothing is
  // sent anywhere; the name is read here in the browser so the panel can show it.

  var panel = document.getElementById('shared-style');
  var packed = new URLSearchParams(location.search).get('mapstyle');

  if (panel && packed !== null) {
    panel.hidden = false;
    var open = document.getElementById('shared-open');
    var nameLine = document.getElementById('shared-name');

    if (/^[A-Za-z0-9_-]{8,}$/.test(packed)) {
      open.href = 'offlinemapspro://?mapstyle=' + packed;
      readStyle(packed).then(function (style) {
        if (!style || typeof style.name !== 'string' || !style.name.trim()) { return; }
        var name = style.name.trim().slice(0, 80);
        nameLine.textContent = 'It is called \u201C' + name + '\u201D' + baseText(style.base) + '.';
        nameLine.hidden = false;
      }).catch(function () { /* the panel still works without the name */ });
    } else {
      document.getElementById('shared-steps').hidden = true;
      document.getElementById('shared-damaged').hidden = false;
    }
  }

  function baseText(base) {
    var names = { standard: 'Standard', bold: 'Bold Colors', dark: 'Dark', outdoors: 'Outdoors', hiking: 'Hiking',
      atlas: 'Atlas', topo: 'Topo', muted: 'Muted', contrast: 'High Contrast', vintage: 'Vintage', blueprint: 'Blueprint' };
    return Object.prototype.hasOwnProperty.call(names, base) ? ', and it starts from the ' + names[base] + ' map' : '';
  }

  function readStyle(text) {
    if (!('DecompressionStream' in window)) { return Promise.resolve(null); }
    var base64 = text.replace(/-/g, '+').replace(/_/g, '/');
    while (base64.length % 4) { base64 += '='; }
    var binary = atob(base64);
    var bytes = new Uint8Array(binary.length);
    for (var i = 0; i < binary.length; i++) { bytes[i] = binary.charCodeAt(i); }
    var stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Response(stream).text().then(function (json) { return JSON.parse(json); });
  }

  // ---- 2. The style picker ---------------------------------------------------

  var picker = document.querySelector('[data-picker]');
  if (picker) {
    var shot = picker.querySelector('[data-picker-shot]');
    var caption = picker.querySelector('[data-picker-caption]');
    picker.addEventListener('click', function (event) {
      var button = event.target.closest('button[data-style]');
      if (!button) { return; }
      picker.querySelectorAll('button[data-style]').forEach(function (other) {
        other.setAttribute('aria-pressed', other === button ? 'true' : 'false');
      });
      var name = button.querySelector('b').textContent;
      shot.removeAttribute('srcset');
      shot.src = '/img/styles/' + button.dataset.style + '-phone.webp';
      shot.alt = 'Soldeu, Andorra, in the ' + name + ' map style';
      if (caption) { caption.textContent = name; }
    });
  }

  // ---- 3. The list of maps ---------------------------------------------------

  var finder = document.getElementById('find-map');
  if (finder) {
    var rows = Array.prototype.slice.call(document.querySelectorAll('.regions tbody tr'));
    var sections = Array.prototype.slice.call(document.querySelectorAll('.continent'));
    var none = document.getElementById('no-maps');
    var plain = function (text) { return text.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); };

    finder.addEventListener('input', function () {
      var wanted = plain(finder.value.trim());
      var shown = 0;
      sections.forEach(function (section) {
        var any = false;
        var country = null, countryHasMatch = false, countryMatches = false;
        Array.prototype.forEach.call(section.querySelectorAll('tbody tr'), function (row) {
          if (row.classList.contains('country')) {
            if (country) { country.hidden = !countryHasMatch; }
            country = row; countryHasMatch = false;
            countryMatches = wanted !== '' && plain(row.textContent).indexOf(wanted) !== -1;
            return;
          }
          var inside = row.classList.contains('sub');
          if (!inside && country) { country.hidden = !countryHasMatch; country = null; }
          var match = wanted === '' || plain(row.textContent).indexOf(wanted) !== -1 || (inside && countryMatches);
          row.hidden = !match;
          if (match) { any = true; shown++; if (inside) { countryHasMatch = true; } }
        });
        if (country) { country.hidden = !countryHasMatch; }
        section.hidden = !any;
      });
      none.hidden = shown !== 0;
    });
  }
})();
