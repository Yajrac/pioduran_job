document.querySelectorAll('.cp-copy').forEach(function (button) {
    button.addEventListener('click', function () {
        const done = () => { button.textContent = 'Copied'; setTimeout(() => { button.textContent = 'Copy'; }, 1500); };
        if (navigator.clipboard) navigator.clipboard.writeText(button.dataset.copy).then(done);
    });
});
