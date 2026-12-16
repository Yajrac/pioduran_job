document.addEventListener('DOMContentLoaded', function () {
    const box = document.getElementById('outcomeFields');
    if (!box) return;
    const outcome = box.querySelector('select[name="outcome"]');
    const start = box.querySelector('input[name="started_on"]');
    const evaluated = box.querySelector('input[name="evaluated_on"]');
    const hireMin = start ? start.min : '';

    function showFields() {
        const value = outcome ? outcome.value : '';
        box.querySelectorAll('[data-show-for]').forEach(function (el) {
            el.hidden = !el.dataset.showFor.split(' ').includes(value);
        });
    }
    function limits() {
        if (!start || !evaluated) return;
        evaluated.min = start.value || hireMin;
        const checks = [
            [start, start.value && start.min && start.value < start.min, 'The start date cannot be earlier than the hire date.'],
            [start, start.value && start.max && start.value > start.max, 'The start date cannot be in the future.'],
            [evaluated, evaluated.value && evaluated.min && evaluated.value < evaluated.min, 'The evaluation date cannot be before the start date.'],
            [evaluated, evaluated.value && evaluated.max && evaluated.value > evaluated.max, 'The evaluation date cannot be in the future.'],
        ];
        start.setCustomValidity(''); evaluated.setCustomValidity('');
        checks.forEach(([field, bad, message]) => { if (bad && !field.validationMessage) field.setCustomValidity(message); });
    }
    function update() { showFields(); limits(); }
    [outcome, start, evaluated].forEach(el => el && ['change', 'input'].forEach(t => el.addEventListener(t, update)));
    update();
});
