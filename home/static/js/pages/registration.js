// Registration steps, password rules and file names (applicant and employer).
// The per-field checks live in register-applicant-checks.js and employer-validation.js;
// they use activeStep, renderStepUI and validatePasswordRules from this file.
let activeStep = Number(document.currentScript.dataset.startStep) || 1;

const PASSWORD_RULES = {
    length: value => value.length >= 8,
    uppercase: value => /[A-Z]/.test(value),
    lowercase: value => /[a-z]/.test(value),
    number: value => /[0-9]/.test(value),
    special: value => /[^A-Za-z0-9]/.test(value),
};

function validatePasswordRules(value) {
    return Object.values(PASSWORD_RULES).every(rule => rule(value));
}

function renderStepUI() {
    [1, 2].forEach(function (step) {
        document.getElementById('step-panel-' + step).hidden = step !== activeStep;
        const item = document.getElementById('indicator-' + step);
        item.classList.toggle('is-current', step === activeStep);
        item.classList.toggle('is-done', step < activeStep);
        if (step === activeStep) item.setAttribute('aria-current', 'step');
        else item.removeAttribute('aria-current');
    });
    document.getElementById('btnBack').hidden = activeStep === 1;
    document.getElementById('btnNext').hidden = activeStep === 2;
    document.getElementById('btnSubmit').hidden = activeStep === 1;
}

(function () {
    const form = document.getElementById('registrationForm');
    const password = document.getElementById('password');

    // ---------- password rules ----------
    function paintRules() {
        Object.entries(PASSWORD_RULES).forEach(([name, rule]) => {
            document.getElementById('rule-' + name).classList.toggle('is-ok', rule(password.value));
        });
    }
    function checkPassword() {
        const ok = validatePasswordRules(password.value);
        password.classList.toggle('field-invalid', !ok);
        password.classList.toggle('field-valid', ok);
        password.setAttribute('aria-invalid', String(!ok));
        document.getElementById('password-feedback').textContent = ok ? '' : 'Password must meet all the rules below.';
        return ok;
    }
    password.addEventListener('input', function () {
        paintRules();
        if (validatePasswordRules(password.value)) checkPassword();
        else password.classList.remove('field-valid');
    });

    // ---------- steps ----------
    function stepIsValid() {
        if (window.validateEmployerStep) return window.validateEmployerStep(activeStep);
        const passwordOk = checkPassword();
        const accountOk = window.validateRegistrationAccount();      // username and confirm password
        if (!passwordOk) password.focus();
        return passwordOk && accountOk;
    }
    function showStep(step) {
        activeStep = step;
        renderStepUI();
        const card = document.querySelector('.rg-card');
        if (card.getBoundingClientRect().top < 0) card.scrollIntoView({ block: 'start' });
        document.querySelector('#step-panel-' + step + ' input').focus({ preventScroll: true });
    }
    function next() { if (stepIsValid()) showStep(2); }
    document.getElementById('btnNext').addEventListener('click', next);
    document.getElementById('btnBack').addEventListener('click', () => showStep(1));
    // Enter in the first step goes to the next step instead of sending the form
    document.getElementById('step-panel-1').addEventListener('keydown', function (event) {
        if (event.key === 'Enter' && event.target.tagName === 'INPUT') { event.preventDefault(); next(); }
    });
    form.addEventListener('submit', function (event) {
        if (window.validateEmployerStep || checkPassword()) return;
        event.preventDefault();
        event.stopImmediatePropagation();
        activeStep = 1;
        renderStepUI();
        password.focus();
    }, true);

    // ---------- chosen file names ----------
    form.querySelectorAll('[data-name-in]').forEach(function (input) {
        const label = document.getElementById(input.dataset.nameIn);
        const empty = label.textContent;
        input.addEventListener('change', function () {
            const file = input.files[0];
            label.textContent = file ? file.name : empty;
            input.closest('.rg-drop').classList.toggle('has-file', Boolean(file));
        });
    });

    // ---------- applicant: send the form once (the employer form has its own guard) ----------
    window.addEventListener('DOMContentLoaded', function () {
        if (window.validateEmployerStep) return;
        const button = document.getElementById('btnSubmit');
        const text = button.textContent;
        form.addEventListener('submit', function (event) {
            if (event.defaultPrevented) return;
            button.disabled = true;
            button.textContent = 'Creating your account…';
        });
        window.addEventListener('pageshow', function () { button.disabled = false; button.textContent = text; });
    });

    paintRules();
    renderStepUI();
})();
