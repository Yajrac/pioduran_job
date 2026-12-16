/* Light / Dark / Auto: apply the saved choice before the page paints. */
(function () {
    var choice = 'auto';
    try { choice = localStorage.getItem('pdTheme') || 'auto'; } catch (e) {}
    if (['light', 'dark', 'auto'].indexOf(choice) < 0) choice = 'auto';
    var dark = choice === 'dark' || (choice === 'auto' && window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches);
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme-choice', choice);
})();
