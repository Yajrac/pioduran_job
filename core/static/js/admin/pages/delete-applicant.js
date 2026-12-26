// Delete one applicant: any [data-delete-applicant] button asks first, then posts the shared form.
(() => {
    const dialog = document.getElementById('deleteApplicantDialog');
    const form = document.getElementById('deleteApplicantForm');
    if (!dialog || !form) return;
    const confirm = document.getElementById('deleteApplicantConfirm');
    const cancel = document.getElementById('deleteApplicantCancel');
    let busy = false;
    document.addEventListener('click', event => {
        const button = event.target.closest('[data-delete-applicant]');
        if (!button || busy) return;
        document.getElementById('deleteApplicantId').value = button.dataset.deleteApplicant;
        dialog.querySelector('[data-delete-name]').textContent = button.dataset.name || 'this applicant';
        dialog.showModal();
    });
    cancel.addEventListener('click', () => dialog.close());
    dialog.addEventListener('cancel', event => { if (busy) event.preventDefault(); });
    confirm.addEventListener('click', () => {
        if (busy) return;
        busy = true; confirm.disabled = cancel.disabled = true; confirm.textContent = 'Deleting...';
        HTMLFormElement.prototype.submit.call(form);
    });
})();
