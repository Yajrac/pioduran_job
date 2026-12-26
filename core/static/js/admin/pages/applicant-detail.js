// Ask before deactivating or activating an applicant account.
(() => {
    const form = document.getElementById('applicantStatusForm');
    const dialog = document.getElementById('applicantStatusDialog');
    if (!form || !dialog) return;
    const confirm = document.getElementById('applicantStatusConfirm');
    const cancel = document.getElementById('applicantStatusCancel');
    let busy = false;
    form.addEventListener('submit', event => {
        event.preventDefault();
        if (!busy && !dialog.open) dialog.showModal();
    });
    cancel.addEventListener('click', () => dialog.close());
    dialog.addEventListener('cancel', event => { if (busy) event.preventDefault(); });
    confirm.addEventListener('click', () => {
        if (busy) return;
        busy = true; confirm.disabled = cancel.disabled = true; confirm.textContent = 'Saving...';
        HTMLFormElement.prototype.submit.call(form);
    });
})();
