(() => {
 const field = document.getElementById('vacancies');
 const error = document.getElementById('vacancies-error');
 function validate() {
  const valid = /^[0-9]+$/.test(field.value) && Number(field.value) >= 1 && Number(field.value) <= 2147483647;
  const message = valid ? '' : 'Enter a whole number of vacancies, at least 1.';
  field.setCustomValidity(message);
  field.setAttribute('aria-invalid', String(!valid));
  error.textContent = message;
 }
 field.addEventListener('input',validate);
 field.addEventListener('blur',validate);
 field.addEventListener('invalid',event => { event.preventDefault(); validate(); field.focus(); });
})();

document.addEventListener('DOMContentLoaded', function () {
    // Review before submitting: the first submit opens a summary; "Submit" posts the form.
    const form = document.getElementById('jobForm');
    const dialog = document.getElementById('reviewDialog');
    const confirm = document.getElementById('confirmJobButton');
    if (!form || !dialog || !confirm || typeof dialog.showModal !== 'function') return;
    const value = name => (form.elements[name] ? form.elements[name].value.trim() : '');
    const selected = name => { const el = form.elements[name]; return el && el.selectedIndex > 0 ? el.options[el.selectedIndex].text : ''; };
    const put = (key, text, fallback) => {
        const el = dialog.querySelector('[data-r="' + key + '"]');
        el.textContent = text || fallback || 'Not provided';
        el.classList.toggle('review-empty', !text);
    };
    function fill() {
        put('title', value('title'));
        put('category', value('category') === 'other' && value('category_other') ? value('category_other') : selected('category'));
        put('job_type', selected('job_type'));
        const amount = Number(value('salary'));
        put('salary', value('salary') ? '₱' + amount.toLocaleString('en-PH', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' / ' + (value('salary_period') || 'month') : '', 'Not specified');
        put('vacancies', value('vacancies'));
        put('location', value('location'));
        const d = value('deadline').split('-').map(Number);
        put('deadline', d.length === 3 && d[0] ? new Date(d[0], d[1] - 1, d[2]).toLocaleDateString('en-PH', {month: 'long', day: 'numeric', year: 'numeric'}) : '');
        const chips = dialog.querySelector('[data-r="skills"]');
        chips.textContent = '';
        const skills = value('required_skills').split(',').map(x => x.trim()).filter(Boolean);
        skills.forEach(skill => { const span = document.createElement('span'); span.textContent = skill; chips.append(span); });
        if (!skills.length) { const empty = document.createElement('p'); empty.className = 'review-empty'; empty.textContent = 'None - applicants will not get a match score.'; chips.append(empty); }
        put('experience', form.elements.experience_required && form.elements.experience_required.checked ? 'Relevant work experience is required.' : '', 'Work experience is not required.');
        put('description', value('description'));
        put('qualifications', value('qualifications'));
        put('responsibilities', value('responsibilities'), 'None listed');
    }
    let sending = false;
    form.addEventListener('submit', function (event) {
        if (sending) return;
        event.preventDefault();
        setTimeout(function () {           // let the skills field finish updating first
            if (!form.reportValidity()) return;
            fill();
            dialog.showModal();
            confirm.focus();
        }, 0);
    });
    dialog.querySelectorAll('[data-review-close]').forEach(b => b.addEventListener('click', () => dialog.close()));
    dialog.addEventListener('cancel', event => { if (sending) event.preventDefault(); });
    confirm.addEventListener('click', function () {
        if (sending) return;
        sending = true;
        confirm.disabled = true;
        confirm.classList.add('is-loading');
        confirm.querySelector('.review-submit-label').textContent = 'Submitting…';
        dialog.querySelectorAll('[data-review-close]').forEach(b => { b.disabled = true; });
        HTMLFormElement.prototype.submit.call(form);
    });
});

document.addEventListener('DOMContentLoaded', function () {
    // "Other" category: show a text field to type the category.
    const category = document.getElementById('category');
    const otherWrap = document.getElementById('categoryOtherWrap');
    const other = document.getElementById('category_other');
    if (category && otherWrap && other) {
        const sync = function (focus) {
            const isOther = category.value === 'other';
            otherWrap.hidden = !isOther;
            other.required = isOther;
            if (isOther && focus) other.focus();
        };
        category.addEventListener('change', function () { sync(true); });
        sync(false);
    }

    // Deadline: no past dates (the server checks too).
    const deadline = document.getElementById('deadline');
    if (deadline && deadline.min) {
        const check = function () {
            deadline.setCustomValidity(deadline.value && deadline.value < deadline.min
                ? 'The deadline cannot be in the past. Choose today or a later date.' : '');
        };
        deadline.addEventListener('input', check);
        deadline.addEventListener('change', check);
        check();
    }
});

document.addEventListener('DOMContentLoaded', function () {
    // Required skills as chips. The plain text field stays the real form value
    // (comma-separated), so the form still works without JavaScript.
    const field = document.getElementById('required_skills');
    const box = document.getElementById('skillBox');
    const chips = document.getElementById('skillChips');
    const entry = document.getElementById('skill_entry');
    if (!field || !box || !chips || !entry) return;
    const MAX = 20;
    const skills = [];
    const clean = text => text.replace(/\s+/g, ' ').trim();

    function add(text) {
        text = clean(text);
        if (!text || skills.length >= MAX) return;
        if (skills.some(s => s.toLowerCase() === text.toLowerCase())) return;
        skills.push(text.slice(0, 60));
    }
    function render() {
        chips.innerHTML = '';
        skills.forEach(function (skill, i) {
            const li = document.createElement('li');
            li.append(skill);
            const remove = document.createElement('button');
            remove.type = 'button';
            remove.textContent = '×';
            remove.setAttribute('aria-label', 'Remove ' + skill);
            remove.addEventListener('click', function () { skills.splice(i, 1); render(); entry.focus(); });
            li.append(remove);
            chips.append(li);
        });
        field.value = skills.join(', ');
        entry.placeholder = skills.length >= MAX ? 'Maximum of 20 skills'
            : (skills.length ? 'Add another skill' : 'Type a skill, then press Enter');
    }
    function commit() {
        entry.value.split(/[,;]+/).forEach(add);
        entry.value = '';
        render();
    }

    field.value.split(/[,;\n|]+/).forEach(add);
    field.hidden = true;
    box.hidden = false;
    render();

    entry.addEventListener('keydown', function (event) {
        if (event.key === 'Enter' || event.key === ',' || event.key === ';') {
            event.preventDefault();
            commit();
        } else if (event.key === 'Backspace' && !entry.value && skills.length) {
            skills.pop();
            render();
        }
    });
    // Choosing an item from the suggestion list adds it right away.
    entry.addEventListener('input', function (event) {
        if (!event.inputType || event.inputType === 'insertReplacementText') commit();
    });
    entry.addEventListener('blur', commit);
    box.addEventListener('click', function (event) { if (event.target === box) entry.focus(); });
    entry.form.addEventListener('submit', commit);
});

document.addEventListener('DOMContentLoaded', function () {
    // Qualifications: picking a common item adds it as a new line; typing still works.
    const pick = document.getElementById('qualification_pick');
    const box = document.getElementById('qualifications');
    if (!pick || !box) return;
    pick.addEventListener('change', function () {
        const item = pick.value.trim();
        pick.value = '';
        if (!item) return;
        const lines = box.value.split('\n').map(l => l.replace(/^[-•]\s*/, '').trim().toLowerCase());
        if (lines.includes(item.toLowerCase())) { box.focus(); return; }
        box.value = (box.value.trim() ? box.value.replace(/\s+$/, '') + '\n' : '') + item;
        box.focus();
        box.setSelectionRange(box.value.length, box.value.length);
    });
});
