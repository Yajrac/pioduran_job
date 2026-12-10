// Theme button: Light -> Dark -> Auto (follows the device). Saved per browser.
(() => {
 const button = document.getElementById('themeToggle');
 if (!button) return;
 const root = document.documentElement;
 const order = ['light', 'dark', 'auto'];
 const names = { light: 'Light', dark: 'Dark', auto: 'Auto' };
 const query = window.matchMedia ? matchMedia('(prefers-color-scheme: dark)') : null;
 function apply(choice) {
  const dark = choice === 'dark' || (choice === 'auto' && query && query.matches);
  root.setAttribute('data-theme', dark ? 'dark' : 'light');
  root.setAttribute('data-theme-choice', choice);
  button.querySelector('.theme-label').textContent = names[choice];
  button.setAttribute('aria-label', 'Theme: ' + names[choice] + (choice === 'auto' ? ' (follows your device)' : '') + '. Change theme');
  button.title = 'Theme: ' + names[choice];
 }
 let choice = root.getAttribute('data-theme-choice') || 'auto';
 apply(choice);
 button.addEventListener('click', () => {
  choice = order[(order.indexOf(choice) + 1) % order.length];
  try { localStorage.setItem('pdTheme', choice); } catch (e) {}
  apply(choice);
 });
 if (query && query.addEventListener) query.addEventListener('change', () => { if (choice === 'auto') apply('auto'); });
})();
