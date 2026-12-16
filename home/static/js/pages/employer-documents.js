// Business documents: the name box is only for "Other"; ask before deleting.
(function () {
    const kind = document.getElementById('id_kind');
    const title = document.querySelector('[data-field="title"]');
    function sync() { title.hidden = kind.value !== 'other'; }
    kind.addEventListener('change', sync);
    sync();
    document.querySelectorAll('[data-confirm-delete]').forEach(function (form) {
        form.addEventListener('submit', function (event) {
            if (!window.confirm('Delete ' + form.dataset.confirmDelete + '? This cannot be undone.')) event.preventDefault();
        });
    });
})();
