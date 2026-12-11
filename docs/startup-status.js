// Show startup failures instead of leaving the preloader running indefinitely.
(() => {
  let complete = false;
  let lastError = '';
  let timeout;
  function show(message) {
    if (complete || !document.body) return;
    lastError = message;
    let panel = document.getElementById('gearhub-startup-error');
    if (!panel) {
      panel = document.createElement('section');
      panel.id = 'gearhub-startup-error';
      panel.setAttribute('role', 'alert');
      panel.style.cssText = 'position:fixed;left:16px;right:16px;bottom:16px;z-index:2147483647;padding:18px;background:#221c25;color:#fff;border:1px solid #c887a9;border-radius:10px;font:14px system-ui;max-height:45vh;overflow:auto';
      const title = document.createElement('strong');
      title.textContent = 'The editor could not finish loading.';
      const details = document.createElement('pre');
      details.id = 'gearhub-startup-details';
      details.style.cssText = 'white-space:pre-wrap;overflow-wrap:anywhere;font:12px monospace;margin:12px 0';
      const refresh = document.createElement('button');
      refresh.textContent = 'Reload editor';
      refresh.onclick = () => location.reload();
      panel.append(title, details, refresh);
      document.body.append(panel);
    }
    document.getElementById('gearhub-startup-details').textContent = message;
  }
  function report(reason) {
    const message = reason?.stack || reason?.message || String(reason || 'Unknown startup error');
    if (document.body) show(message);
    else document.addEventListener('DOMContentLoaded', () => show(message), {once:true});
  }
  window.__gearhubStartupComplete = () => {
    complete = true;
    clearTimeout(timeout);
    document.getElementById('gearhub-startup-error')?.remove();
  };
  window.addEventListener('unhandledrejection', event => report(event.reason));
  window.addEventListener('error', event => {
    if (event.error) report(event.error);
    else if (event.target?.tagName === 'SCRIPT' && event.target.src)
      report(new Error('Could not load script: ' + event.target.src));
  }, true);
  timeout = setTimeout(() => {
    if (!complete) show(lastError || 'Startup has taken over 60 seconds. Reload the editor; if this continues, send the first error from the browser console.');
  }, 60000);
})();
