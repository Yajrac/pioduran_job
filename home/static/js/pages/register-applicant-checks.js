(function () {
    const form = document.getElementById('registrationForm');
    const ids = ['first_name', 'last_name', 'middle_name', 'phone_number'];
    const serverErrors = JSON.parse(document.getElementById('registration-field-errors').textContent) || {};
    function validate(field) {
        const value = field.value.trim();
        let message = '';
        if (field.id === 'phone_number') {
            if (!/^09[0-9]{9}$/.test(value)) message = 'Enter an 11-digit mobile number starting with 09.';
        } else if (!value && field.id !== 'middle_name') {
            message = 'This name is required.';
        } else if (value && (!/\p{L}/u.test(value) || !/^[\p{L}\p{M} .?'\-]+$/u.test(value))) {
            message = 'Use letters, spaces, apostrophes, hyphens or periods only. Numbers are not allowed.';
        }
        field.setCustomValidity(message);
        field.classList.toggle('field-invalid', Boolean(message));
        field.classList.toggle('field-valid', !message && Boolean(value));
        field.setAttribute('aria-invalid', String(Boolean(message)));
        document.getElementById(field.id + '-feedback').textContent = message;
        return !message;
    }
    ids.forEach(id => {
        const field = document.getElementById(id);
        ['input', 'blur'].forEach(event => field.addEventListener(event, () => validate(field)));
        field.addEventListener('invalid', event => { event.preventDefault(); validate(field); });
        if (serverErrors[id]) validate(field);
    });
    form.addEventListener('submit', event => {
        const invalid = ids.map(id => document.getElementById(id)).filter(field => !validate(field));
        if (invalid.length) {
            event.preventDefault(); event.stopImmediatePropagation();
            activeStep = 2; renderStepUI(); invalid[0].focus();
        }
    }, true);
})();

(function () {
// data-username-url: where to ask if a username is already taken
 const usernameUrl = document.currentScript.dataset.usernameUrl;
 const username = document.getElementById('username');
 const password = document.getElementById('password');
 const confirm = document.getElementById('confirm_password');
 const form = document.getElementById('registrationForm');
 let timer, revision = 0, checked = '', available = false;
 function paint(field, message, valid) {
  field.setCustomValidity(message);
  field.classList.toggle('field-invalid', Boolean(message));
  field.classList.toggle('field-valid', Boolean(valid));
  field.setAttribute('aria-invalid', String(Boolean(message)));
  document.getElementById(field.id + '-feedback').textContent = message;
 }
 function match(show = true) {
  const valid = Boolean(confirm.value) && confirm.value === password.value;
  paint(confirm, valid ? '' : (show ? 'Passwords do not match.' : ''), valid);
  return valid;
 }
 async function check() {
  const value = username.value.trim(), current = ++revision;
  if (!value) { paint(username, 'Username is required.', false); return; }
  try {
   const response = await fetch(usernameUrl + "?username=" + encodeURIComponent(value), {cache:'no-store'});
   if (!response.ok) throw new Error();
   const data = await response.json();
   if (current !== revision || username.value.trim() !== value) return;
   checked = value; available = data.available;
   paint(username, data.error, available);
  } catch (_) {
   if (current === revision) paint(username, 'Unable to check username. Please try again.', false);
  }
 }
 username.addEventListener('input', () => {
  clearTimeout(timer); ++revision; available = false; checked = '';
  paint(username, '', false);
  username.setCustomValidity('Please wait for the username check.');
  timer = setTimeout(check, 350);
 });
 username.addEventListener('blur', () => { clearTimeout(timer); check(); });
 confirm.addEventListener('input', () => match());
 confirm.addEventListener('blur', () => match());
 password.addEventListener('input', () => { if (confirm.value) match(); });
 [username,confirm].forEach(field => field.addEventListener('invalid', event => event.preventDefault()));
 window.validateRegistrationAccount = () => {
  const matches = match();
  if (checked !== username.value.trim() || !available) { check(); username.focus(); return false; }
  if (!matches) { confirm.focus(); return false; }
  return true;
 };
 form.addEventListener('submit', event => {
  if (!window.validateRegistrationAccount()) {
   event.preventDefault(); event.stopImmediatePropagation(); activeStep = 1; renderStepUI();
  }
 }, true);
 if (username.value) check();
})();
