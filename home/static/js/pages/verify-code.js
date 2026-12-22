// Six code boxes that act like one field: type, paste, arrows and backspace.
(function () {
    const boxes = Array.from(document.querySelectorAll('.otp-box'));
    const hidden = document.getElementById('otp');
    const form = document.getElementById('verificationForm');
    const feedback = document.getElementById('otp-feedback');
    const digits = text => text.replace(/\D/g, '').slice(0, boxes.length);

    function sync() {
        hidden.value = boxes.map(box => box.value).join('');
        boxes.forEach(box => box.classList.toggle('filled', Boolean(box.value)));
        if (hidden.value.length === boxes.length) feedback.textContent = '';
    }
    boxes.forEach(function (box, i) {
        box.addEventListener('input', function () {
            box.value = digits(box.value).slice(0, 1);
            sync();
            if (box.value && boxes[i + 1]) boxes[i + 1].focus();
        });
        box.addEventListener('keydown', function (event) {
            if (event.key === 'Backspace' && !box.value && i) {
                boxes[i - 1].value = '';
                boxes[i - 1].focus();
                sync();
            }
            if (event.key === 'ArrowLeft' && i) boxes[i - 1].focus();
            if (event.key === 'ArrowRight' && boxes[i + 1]) boxes[i + 1].focus();
        });
        box.addEventListener('paste', function (event) {
            event.preventDefault();
            const code = digits(event.clipboardData.getData('text'));
            if (!code) return;
            code.split('').forEach((digit, n) => { boxes[n].value = digit; });
            sync();
            boxes[code.length - 1].focus();
        });
    });
    form.addEventListener('submit', function (event) {
        sync();
        if (hidden.value.length === boxes.length) return;
        event.preventDefault();
        feedback.textContent = 'Enter all 6 digits of the code.';
        (boxes.find(box => !box.value) || boxes[0]).focus();
    });
    boxes[0].focus();
})();

// "Resend code": stays off for the seconds the server says, then can be pressed once.
(function () {
    const button = document.getElementById('resendBtn');
    if (!button) return;
    let left = parseInt(button.dataset.wait, 10) || 0;
    const label = 'Resend code';
    function tick() {
        if (left <= 0) { button.disabled = false; button.textContent = label; return; }
        button.disabled = true;
        button.textContent = label + ' (0:' + String(left).padStart(2, '0') + ')';
        left -= 1;
        setTimeout(tick, 1000);
    }
    tick();
    document.getElementById('resendForm').addEventListener('submit', function (event) {
        if (button.disabled) { event.preventDefault(); return; }
        setTimeout(function () { button.disabled = true; button.textContent = 'Sending…'; }, 0);
    });
})();
