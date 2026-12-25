(function(){
  var data = window.DOSSIERDATA || {fiches: []};
  var fiches = data.fiches || [];
  var q = document.getElementById('q');
  var results = document.getElementById('results');
  var empty = document.getElementById('empty');
  var chips = document.getElementById('chips');

  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  function norm(s){ return (s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,''); }

  function score(f, terms){
    var hay = norm([f.procedure, f.description, (f.pieces||[]).join(' '), (f.tags||[]).join(' '), f.categorie].join(' '));
    var s = 0;
    terms.forEach(function(t){ if(t && hay.indexOf(t) >= 0) s += 1; });
    return s;
  }

  function render(list){
    results.innerHTML = list.map(function(f){
      var ok = f.confiance === 'verifie';
      var pieces = (f.pieces && f.pieces.length) ? '<b>Pièces à fournir</b><ul>' + f.pieces.map(function(p){ return '<li>'+esc(p)+'</li>'; }).join('') + '</ul>' : '<p class="desc" style="margin:6px 0 0">Pièces : information en cours de vérification.</p>';
      var cout = f.cout ? ((f.cout.montant != null ? esc(f.cout.montant) + ' ' + esc(f.cout.devise||'') : 'À confirmer') + (f.cout.note ? ' — ' + esc(f.cout.note) : '')) : 'À confirmer';
      var delai = f.delai ? (f.delai.texte || (f.delai.jours_min != null ? (f.delai.jours_min + (f.delai.jours_max ? '–' + f.delai.jours_max : '') + ' jours') : 'À confirmer')) : 'À confirmer';
      var lieux = (f.lieux && f.lieux.length) ? f.lieux.map(esc).join(', ') : 'À confirmer';
      var src = f.source || {};
      return '<article class="card">' +
        '<div class="cat">' + esc(f.categorie || 'Démarche') + '</div>' +
        '<h2>' + esc(f.procedure) + '<span class="badge ' + (ok ? 'ok' : 'warn') + '">' + (ok ? '✓ vérifié' : '⚠ à vérifier') + '</span></h2>' +
        '<p class="desc">' + esc(f.description || '') + '</p>' +
        '<div class="facts">' +
          '<div class="fact"><b>Coût</b><span>' + esc(cout) + '</span></div>' +
          '<div class="fact"><b>Délai</b><span>' + esc(delai) + '</span></div>' +
          '<div class="fact" style="grid-column:1/-1"><b>Où</b><span>' + esc(lieux) + '</span></div>' +
        '</div>' + pieces +
        '<div class="src">Source : <a href="' + esc(src.url||'#') + '" target="_blank" rel="noopener">' + esc(src.titre || src.url || 'source officielle') + '</a> · consultée le ' + esc(src.consulte_le || '—') + '</div>' +
      '</article>';
    }).join('');
    empty.hidden = list.length > 0;
  }

  function run(){
    var raw = norm(q.value).trim();
    if(!raw){ render(fiches); return; }
    var terms = raw.split(/\s+/).filter(function(t){ return t.length > 1; });
    var scored = fiches.map(function(f){ return {f: f, s: score(f, terms)}; }).filter(function(x){ return x.s > 0; }).sort(function(a,b){ return b.s - a.s; });
    render(scored.map(function(x){ return x.f; }));
  }

  chips.innerHTML = fiches.map(function(f){ return '<button type="button" data-q="'+esc(f.procedure)+'">'+esc(f.procedure)+'</button>'; }).join('');
  chips.addEventListener('click', function(e){ var b = e.target.closest('button'); if(!b) return; q.value = b.getAttribute('data-q'); run(); });
  document.getElementById('searchForm').addEventListener('submit', function(e){ e.preventDefault(); run(); });
  q.addEventListener('input', run);
  render(fiches);
})();
