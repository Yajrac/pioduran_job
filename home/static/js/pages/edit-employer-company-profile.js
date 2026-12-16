(function () {
    const about = document.getElementById(document.currentScript.dataset.aboutId);
    const count = document.getElementById('aboutCount');
    if (about && count) {
        const update = () => { count.textContent = about.value.trim().length; };
        about.addEventListener('input', update); update();
    }
    const file = document.getElementById(document.currentScript.dataset.logoId);
    if (file) {
        file.addEventListener('change', function () {
            const preview = document.getElementById('logoPreview');
            const chosen = file.files && file.files[0];
            if (!chosen || !chosen.type.startsWith('image/')) return;
            const img = document.createElement('img');
            img.className = 'cp-logo'; img.id = 'logoPreview'; img.alt = 'New logo preview'; img.width = 88; img.height = 88;
            img.src = URL.createObjectURL(chosen);
            preview.replaceWith(img);
        });
    }
})();
