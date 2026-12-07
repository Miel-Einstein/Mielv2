/* Notifications de l'organisateur : cloche dans l'en-tête, bulle au-dessus de l'assistant,
   et liaison de son Telegram personnel pour recevoir les alertes là-bas aussi. */
(function () {
  if (!window.Miel) return;
  const { $, esc, api, toast, openSheet } = Miel;
  const btn = $('#notifBtn'), badge = $('#notifBadge'), bubble = $('#notifBubble');
  if (!btn) return;
  const LOC = (window.MielUI && window.MielUI.locale) || 'fr-FR';
  let last = { unread: 0, items: [] }, tg = null, tgPoll = null;
  const seenKey = 'miel_notif_seen';
  const seen = () => { try { return +(sessionStorage.getItem(seenKey) || 0); } catch (e) { return 0; } };
  const setSeen = id => { try { sessionStorage.setItem(seenKey, String(id)); } catch (e) {} };
  const tr = el => { if (window.MielUI && window.MielUI.translate) window.MielUI.translate(el); return el; };

  function paint() {
    const n = last.unread;
    badge.hidden = !n; badge.textContent = n > 9 ? '9+' : String(n);
    btn.setAttribute('aria-label', n ? n + ' notifications' : 'Notifications');
    const top = (last.items.find(i => !i.read) || {}).id || 0;
    if (bubble) {
      if (n && top > seen() && !document.body.classList.contains('bot-open')) {
        bubble.innerHTML = '🔔 ' + n + ' <span>' + (n === 1 ? 'nouvelle alerte' : 'nouvelles alertes') + '</span>';
        bubble.hidden = false; tr(bubble);
      } else bubble.hidden = true;
    }
  }
  async function load() {
    try { last = await api('/api/me/notifications/'); paint(); } catch (e) { /* hors ligne : on réessaiera */ }
  }
  function tgBlock() {
    if (!tg || !tg.bot) return '';
    return '<div class="notif-tg">' + (tg.linked
      ? '<span>📲 <b>Telegram</b> : <span>tu reçois aussi tes alertes sur Telegram.</span></span> <button type="button" class="btn sm ghost" id="tgUnlink">Délier</button>'
      : '<span>📲 <span>Reçois aussi tes alertes sur Telegram.</span></span> <a class="btn sm gold" id="tgLink" target="_blank" rel="noopener" href="' + esc(tg.link) + '">Relier mon Telegram</a><small class="muted" style="flex-basis:100%">Telegram s\'ouvre : touche « Démarrer », puis reviens ici.</small>') + '</div>';
  }
  function list() {
    if (!last.items.length) return '<p class="muted">Aucune notification pour l\'instant. Les alertes de l\'Alerter arriveront ici.</p>';
    return '<div class="notif-list">' + last.items.map(i =>
      '<a class="notif-it' + (i.read ? '' : ' new') + '" href="' + esc(i.url || '#') + '"><b>' + esc(i.title) + '</b>' +
      '<small class="muted">' + (i.event ? esc(i.event) + ' · ' : '') + new Date(i.at).toLocaleString(LOC, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) + '</small>' +
      (i.text ? '<span class="tx">' + esc(i.text.length > 220 ? i.text.slice(0, 220) + '…' : i.text) + '</span>' : '') + '</a>').join('') + '</div>';
  }
  async function open() {
    if (bubble) bubble.hidden = true;
    try { tg = await api('/api/me/telegram/'); } catch (e) { tg = null; }
    const sh = openSheet('<h3>🔔 Notifications</h3>' + tgBlock() + list());
    tr(sh); bindSheet(sh);
    const top = (last.items[0] || {}).id || 0; setSeen(top);
    if (last.unread) { try { last = await api('/api/me/notifications/', { method: 'POST', json: { read: 'all' } }); } catch (e) {} badge.hidden = true; }
  }
  function bindSheet(sh) {
    const u = $('#tgUnlink', sh);
    if (u) u.onclick = async () => { tg = await api('/api/me/telegram/', { method: 'POST', json: { unlink: true } }); toast('Telegram délié'); refreshTg(sh); };
    const l = $('#tgLink', sh);
    if (l) l.onclick = () => { // on attend que la personne touche « Démarrer » dans Telegram
      clearInterval(tgPoll); let n = 0;
      tgPoll = setInterval(async () => {
        if (++n > 40) return clearInterval(tgPoll);
        try { const s = await api('/api/me/telegram/'); if (s.linked) { clearInterval(tgPoll); tg = s; toast('Telegram relié ✦'); refreshTg(sh); } } catch (e) {}
      }, 3000);
    };
  }
  function refreshTg(sh) {
    const old = $('.notif-tg', sh); if (!old) return;
    const d = document.createElement('div'); d.innerHTML = tgBlock(); const nw = d.firstChild; if (!nw) return;
    old.replaceWith(nw); tr(nw); bindSheet(sh);
  }
  btn.onclick = open;
  if (bubble) bubble.onclick = open;
  window.MielNotif = { open, load };
  load();
  setInterval(() => { if (document.visibilityState === 'visible') load(); }, 120000);
})();
