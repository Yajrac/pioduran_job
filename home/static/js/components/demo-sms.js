document.addEventListener('DOMContentLoaded', function () {
    const button = document.querySelector('[data-demo-code]');
    if (!button) return;
    button.addEventListener('click', function () {
        const digits = button.dataset.demoCode.split('');
        const boxes = document.querySelectorAll('.otp-box');
        boxes.forEach(function (box, i) {
            box.value = digits[i] || '';
            box.classList.toggle('filled', Boolean(box.value));
            box.dispatchEvent(new Event('input', { bubbles: true }));
        });
        const hidden = document.getElementById('otp');
        if (hidden) hidden.value = button.dataset.demoCode;
        const submit = document.querySelector('#verificationForm [type="submit"], form [type="submit"]');
        if (submit) { submit.disabled = false; submit.focus(); }
    });
});
