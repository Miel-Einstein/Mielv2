/* Offre de l'événement : essai (compte à rebours, places), forfaits (-20 % pendant l'essai), petits plus.
   Pas encore de paiement en ligne : la demande est enregistrée, l'équipe Miel confirme le paiement. */
(function () {
  const { $, $$, esc, api, toast, openSheet, closeSheet } = Miel;
  const EV = window.EVENT;
  const URL_ = '/api/e/' + EV.slug + '/offre/';
  let OF = null;
  const eur = c => (c / 100).toFixed(2).replace('.', ',') + ' €';
  const left = s => {
    if (s <= 0) return 'terminé';
    const d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600), m = Math.floor(s % 3600 / 60);
    return d ? d + ' j ' + h + ' h' : h ? h + ' h ' + m + ' min' : m + ' min';
  };

  function banner() {
    if (!OF || (!OF.trial && OF.people_limit === null)) return '';
    const lim = OF.people_limit, used = OF.people_used, pct = lim ? Math.min(100, Math.round(used * 100 / lim)) : 0;
    const full = lim !== null && used >= lim, near = lim !== null && !full && used >= lim - Math.max(1, Math.floor(lim / 10));
    let head;
    if (OF.read_only) head = '<b style="color:var(--bad)">⚠️ <span>Essai terminé : lecture seule</span></b><br><span class="muted" style="font-size:13px"><span>Tout est gardé, rien n\'est supprimé.</span> <span>Prolonge l\'essai ou choisis un forfait pour continuer.</span></span>';
    else if (OF.trial) head = '<b>🎁 Essai gratuit</b> · <span class="' + (OF.seconds_left < 2 * 86400 ? 'pill warn' : 'pill') + '" id="ofLeft">il reste ' + left(OF.seconds_left) + '</span><br><span class="muted" style="font-size:13px"><span>Choisis ton forfait pendant l\'essai</span> : <b style="color:var(--honey)">-' + OF.discount + ' %</b></span>';
    else head = '<b>💎 ' + esc(OF.name) + '</b>';
    return '<div class="card offer-bar' + (OF.read_only || full ? ' bad' : near ? ' warn' : '') + '">' +
      '<div style="flex:1 1 240px">' + head + '</div>' +
      (lim !== null ? '<div style="flex:1 1 180px"><div class="row" style="justify-content:space-between;font-size:13px"><span>' + (full || near ? '⚠️ ' : '') + '<span>Personnes</span></span><b>' + used + ' / ' + lim + '</b></div><div class="offer-meter"><i style="width:' + pct + '%"></i></div></div>' : '') +
      '<button class="btn sm gold" data-offer-open>💎 Voir les offres</button></div>';
  }

  function sheet(focusPlans) {
    const plans = OF.plans.filter(p => p.can_buy);
    const sug = plans.filter(p => p.suggested), other = plans.filter(p => !p.suggested);
    const planRow = p => '<div class="offer-plan' + (p.suggested ? ' sug' : '') + '"><div style="flex:1;min-width:150px"><b><span>' + esc(p.name) + '</span></b><br><span class="muted" style="font-size:12.5px">' + (p.people === null ? '<span>Invités illimités</span>' : '<span>Jusqu\'à</span> ' + p.people + ' <span>personnes</span>') + '</span></div>' +
      '<div style="text-align:right">' + (p.discount ? '<s class="muted" style="font-size:12px">' + eur(p.base) + '</s><br>' : '') + '<b style="font-size:18px;color:var(--honey)">' + eur(p.price) + '</b></div>' +
      '<button class="btn sm gold" data-buy="plan:' + p.key + '">Choisir</button></div>';
    const feats = Object.values(OF.features);
    const sh = openSheet('<h3>💎 Offres pour cet événement</h3>' +
      (OF.trial ? '<p class="muted" style="margin:4px 0 10px">' + (OF.read_only ? '<span>Ton essai est terminé : l\'événement est en lecture seule, rien n\'est supprimé.</span>' : '<span>Essai gratuit</span> : <span>il reste</span> <b>' + left(OF.seconds_left) + '</b><br><span>Pendant l\'essai, chaque forfait coûte moins cher</span> : <b>-' + OF.discount + ' %</b>') + '</p>' : '') +
      (plans.length ? '<h4 style="margin:12px 0 6px">' + (focusPlans ? '👉 ' : '') + '<span>Forfaits, payés une seule fois</span></h4><div class="grid" style="gap:8px">' + sug.map(planRow).join('') + '</div>' +
        (other.length ? '<details style="margin-top:8px"><summary class="muted">Autres forfaits</summary><div class="grid" style="gap:8px;margin-top:8px">' + other.map(planRow).join('') + '</div></details>' : '') : '') +
      '<h4 style="margin:16px 0 6px">Petits plus</h4><div class="grid" style="gap:6px">' + OF.extras.filter(x => x.can_buy).map(x => '<div class="row offer-extra"><span style="flex:1"><span>' + esc(x.name) + '</span></span><b>' + eur(x.price) + '</b><button class="btn sm" data-buy="extra:' + x.key + '">Ajouter</button></div>').join('') + '</div>' +
      '<h4 style="margin:16px 0 6px">Fonctions premium</h4><div class="grid" style="gap:4px;font-size:13.5px">' + feats.map(f => '<div>' + (f.on ? '✅ ' : '🔒 ') + '<span>' + esc(f.label) + '</span></div>').join('') + '</div>' +
      (OF.pending.length ? '<p class="pill warn" style="display:inline-block;margin-top:12px;white-space:normal">⏳ <span>En attente de paiement</span> : ' + OF.pending.map(p => '<span>' + esc(p.label) + '</span>').join(', ') + '</p>' : '') +
      (!OF.demo_payments ? '<p class="muted" style="font-size:12.5px;margin-top:10px">Le paiement en ligne arrive bientôt. En attendant, ta demande est enregistrée et l\'équipe Miel te contacte pour le paiement ; l\'achat s\'active dès qu\'il est confirmé.</p>' : '<p class="muted" style="font-size:12.5px;margin-top:10px"><span>Mode démonstration</span> : <span>l\'achat s\'active tout de suite, sans paiement.</span></p>') +
      '<button class="btn ghost" style="margin-top:12px" data-close>Fermer</button>');
    $$('[data-buy]', sh).forEach(b => b.onclick = () => buy(b.dataset.buy, b));
    $('[data-close]', sh).onclick = closeSheet;
  }

  async function buy(kind, btn) {
    btn.disabled = true;
    try {
      const r = await api(URL_ + 'acheter/', { method: 'POST', json: { kind } });
      OF = r.offer;
      toast(r.purchase.status === 'paid' ? '✅ ' + r.purchase.label : '⏳ ' + r.purchase.label);
      window.dispatchEvent(new Event('miel:event-changed'));
      // À chaque renouvellement (prolongation, petit plus), on présente l'offre de forfait
      if (kind.startsWith('extra:') && OF.plans.some(p => p.can_buy)) sheet(true); else closeSheet();
    } catch (e) { toast(e.message); btn.disabled = false; }
  }

  function paint() {
    const box = document.getElementById('offerBox');
    if (!box || !OF || box.dataset.done) return;
    box.dataset.done = '1';
    box.innerHTML = banner();
    const b = box.querySelector('[data-offer-open]'); if (b) b.onclick = () => sheet(false);
  }

  async function load() {
    try { OF = await api(URL_); } catch (e) { return; }
    const box = document.getElementById('offerBox'); if (box) delete box.dataset.done;
    paint();
    if (/[?&]flash=offre\b/.test(location.search)) { sheet(true); history.replaceState(null, '', location.pathname); }
  }
  // Le panneau se redessine souvent : on remet la barre à chaque fois
  new MutationObserver(paint).observe(document.getElementById('main') || document.body, { childList: true, subtree: true });
  window.addEventListener('miel:event-changed', () => setTimeout(load, 300));
  Miel.on && Miel.on('wish', () => setTimeout(load, 300));
  setInterval(() => { if (OF && OF.trial && OF.seconds_left > 0) { OF.seconds_left = Math.max(0, OF.seconds_left - 60); const el = document.getElementById('ofLeft'); if (el) el.textContent = 'il reste ' + left(OF.seconds_left); if (!OF.seconds_left) load(); } }, 60000);
  Miel.offer = { load, open: () => OF && sheet(false) };
  load();
})();
