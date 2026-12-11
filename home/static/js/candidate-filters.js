// Applicants list: filters apply on their own - dropdowns at once, the text boxes
// (confirmed skill, keyword in resume) after a short pause in typing.
(function () {
    var form = document.getElementById('candidateFilters');
    if (!form) return;
    var boxes = ['candidateSkill', 'candidateKeyword']
        .map(function (id) { return document.getElementById(id); })
        .filter(Boolean);
    var timer;
    var KEY = 'candidateFilters.focus';

    function submit(fromBox) {
        clearTimeout(timer);
        try { if (fromBox) sessionStorage.setItem(KEY, fromBox.id); } catch (e) {}
        // A new filter starts again on page 1.
        var page = form.querySelector('input[name=page]');
        if (page) page.remove();
        form.requestSubmit ? form.requestSubmit() : form.submit();
    }

    form.addEventListener('change', function (event) {
        if (event.target.tagName === 'SELECT') submit(null);
    });

    boxes.forEach(function (box) {
        var last = box.value;
        box.addEventListener('input', function () {
            clearTimeout(timer);
            if (box.value.trim() === last.trim()) return;
            timer = setTimeout(function () { submit(box); }, 600);
        });
    });

    // Keep typing where you left off after the page reloads with the new results.
    var focusId = null;
    try { focusId = sessionStorage.getItem(KEY); sessionStorage.removeItem(KEY); } catch (e) {}
    var target = focusId && document.getElementById(focusId);
    if (target) {
        target.focus();
        var end = target.value.length;
        target.setSelectionRange(end, end);
    }
})();
