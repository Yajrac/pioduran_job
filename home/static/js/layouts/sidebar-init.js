/* Apply the remembered sidebar state before the page paints (no jump). */
(function () {
    var saved = null;
    try { saved = localStorage.getItem('esSidebar'); } catch (e) {}
    if (saved === 'collapsed' || (saved === null && window.innerWidth <= 1024)) {
        document.documentElement.classList.add('es-collapsed');
    }
})();
