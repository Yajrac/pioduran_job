(() => {
 const toggle = document.getElementById('employerMenuToggle');
 const close = document.getElementById('employerMenuClose');
 const sidebar = document.getElementById('employerSidebar');
 const main = document.querySelector('.dashboard-main');
 const mobile = matchMedia('(max-width:768px)');
 let opened = false;
 function setOpen(value) {
  opened = value && mobile.matches;
  document.body.classList.toggle('employer-menu-open', opened);
  toggle.setAttribute('aria-expanded',String(opened));
  toggle.disabled = opened;
  sidebar.inert = mobile.matches && !opened;
  main.inert = opened;
  if (opened) close.focus();
 }
 toggle.addEventListener('click', () => setOpen(true));
 close.addEventListener('click', () => { setOpen(false); toggle.focus(); });
 sidebar.addEventListener('click', event => { if (event.target.closest('a')) setOpen(false); });
 document.addEventListener('keydown', event => {
  if (!opened) return;
  if (event.key === 'Escape') { setOpen(false); toggle.focus(); }
  if (event.key === 'Tab') {
   const items = sidebar.querySelectorAll('button,a[href]');
   const first = items[0], last = items[items.length-1];
   if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
   else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  }
 });
 mobile.addEventListener('change', () => setOpen(false));
 setOpen(false);
})();

// Desktop: collapse the sidebar to icons; remember the choice in this browser.
(() => {
 const button = document.getElementById('esCollapse');
 if (!button) return;
 const root = document.documentElement;
 function sync() {
  const collapsed = root.classList.contains('es-collapsed');
  button.setAttribute('aria-expanded', String(!collapsed));
  button.setAttribute('aria-label', collapsed ? 'Expand sidebar' : 'Collapse sidebar');
  button.title = collapsed ? 'Expand sidebar' : 'Collapse sidebar';
 }
 button.addEventListener('click', () => {
  root.classList.toggle('es-collapsed');
  try { localStorage.setItem('esSidebar', root.classList.contains('es-collapsed') ? 'collapsed' : 'open'); } catch (e) {}
  sync();
 });
 sync();
})();
