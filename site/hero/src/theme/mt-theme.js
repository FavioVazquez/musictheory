/* mt-theme: the site's one theme switch (design spec 2026-11-30). Load once per page, after the bar (or defer).
   Stored choice in localStorage 'mt-theme' wins; with nothing stored the page follows prefers-color-scheme, live.
   Sets data-theme (studio, home) and data-mode (course) on <html>, keeps every [data-mt-theme] button's aria-pressed
   true in dark, and fires a 'mt-theme' event on document (detail: 'light' | 'dark') for canvases that redraw. */
(function () {
  if (window.MTTheme) return;
  var root = document.documentElement, KEY = 'mt-theme', mq = matchMedia('(prefers-color-scheme: dark)');
  function stored() { try { var t = localStorage.getItem(KEY); return t === 'dark' || t === 'light' ? t : null; } catch (e) { return null; } }
  function sync() { var on = String(root.dataset.theme === 'dark'); document.querySelectorAll('[data-mt-theme]').forEach(function (b) { b.setAttribute('aria-pressed', on); }); }
  function apply(t) {
    var was = root.dataset.theme; root.dataset.theme = t; root.dataset.mode = t; root.style.colorScheme = t; sync();
    if (was !== t) document.dispatchEvent(new CustomEvent('mt-theme', { detail: t }));
  }
  function set(t) { try { localStorage.setItem(KEY, t); } catch (e) {} apply(t); }
  apply(stored() || root.dataset.theme || (mq.matches ? 'dark' : 'light'));
  document.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('[data-mt-theme]'); if (!b) return;
    set(root.dataset.theme === 'dark' ? 'light' : 'dark');
  });
  if (mq.addEventListener) mq.addEventListener('change', function (e) { if (!stored()) apply(e.matches ? 'dark' : 'light'); });
  addEventListener('storage', function (e) { if (e.key === KEY && (e.newValue === 'dark' || e.newValue === 'light')) apply(e.newValue); });
  addEventListener('pageshow', function (e) { if (e.persisted) apply(stored() || (mq.matches ? 'dark' : 'light')); });   // Back/Forward from the bfcache
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', sync);
  window.MTTheme = { get: function () { return root.dataset.theme; }, set: set, sync: sync };
})();
