/* Site analytics for playdailyblocks.com (Dec 14, 2026).
   Counts page views and clicks on the App Store and "Play in your browser" links, with the
   campaign token (?ct=) or the page's own source (data-ct on this script tag, e.g. the airport
   screens' /s/ QR page). No cookies and no IP addresses: a visit is a random id kept for the
   browser tab's session. Sent with sendBeacon, so it never holds a page or a redirect up. */
(function () {
  var EP = 'https://ordawguztxzdskfigwlf.supabase.co/functions/v1/site-event';
  var me = document.currentScript;
  function rand() {
    var a = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789', s = '';
    for (var i = 0; i < 16; i++) s += a.charAt(Math.floor(Math.random() * a.length));
    return s;
  }
  var vid;
  try {
    vid = sessionStorage.getItem('db_visit');
    if (!vid) { vid = rand(); sessionStorage.setItem('db_visit', vid); }
  } catch (e) { vid = rand(); }
  var q = new URLSearchParams(location.search);
  var ct = (q.get('ct') || (me && me.getAttribute('data-ct')) || '').replace(/[^A-Za-z0-9_.-]/g, '').slice(0, 40);
  var code = (q.get('c') || '').replace(/[^A-Za-z0-9]/g, '').slice(0, 12);
  if (!ct && code && location.pathname.indexOf('/free') === 0) ct = 'free_' + code.toLowerCase();
  var ua = navigator.userAgent || '';
  var device = /iPad|Tablet/i.test(ua) ? 'tablet' : (/Mobi|iPhone|Android/i.test(ua) ? 'phone' : 'desktop');
  var ref = '';
  try {
    if (document.referrer) {
      var h = new URL(document.referrer).hostname.toLowerCase();
      if (h && h !== location.hostname) ref = h;
    }
  } catch (e) {}
  /* DLES.gg links to /play?ref=dles.gg and drops our tag, so its visits count as ct=dles_gg. The tag
     goes into the address too, because the browser game and the App Store button read it from there. */
  if (!ct && (q.get('ref') === 'dles.gg' || ref === 'dles.gg')) {
    ct = 'dles_gg';
    try {
      q.set('ct', ct);
      history.replaceState(history.state, '', location.pathname + '?' + q + location.hash);
    } catch (e) {}
  }
  function send(events) {
    var body = JSON.stringify({ visit_id: vid, events: events });
    try {
      if (navigator.sendBeacon && navigator.sendBeacon(EP, new Blob([body], { type: 'text/plain' }))) return;
    } catch (e) {}
    try { fetch(EP, { method: 'POST', body: body, keepalive: true, headers: { 'Content-Type': 'text/plain' } }); } catch (e) {}
  }
  function base(name) {
    var ev = { name: name, path: location.pathname, device: device };
    if (ct) ev.ct = ct;
    if (ref) ev.ref_host = ref;
    return ev;
  }
  window.dbTrackClick = function (target) {
    var ev = base('click');
    ev.target = target;
    send([ev]);
  };
  send([base('page_view')]);
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    if (/apps\.apple\.com/.test(href)) window.dbTrackClick('app_store');
    else if (/(^|\/)play\/?($|\?)/.test(href)) window.dbTrackClick('play_web');
    else if (/^https:\/\/dles\.gg\//.test(href)) window.dbTrackClick('other'); /* the footer badge, our only 'other' */
  }, true);
})();
