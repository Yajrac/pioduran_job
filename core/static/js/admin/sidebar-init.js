// Restore navigation size before any sidebar content is painted.
document.body.classList.add('sidebar-initializing');
try {
    if (matchMedia('(min-width:769px)').matches && localStorage.getItem('peso-sidebar-collapsed') === 'true') {
        document.body.classList.add('sidebar-collapsed');
    }
} catch (_) {}
