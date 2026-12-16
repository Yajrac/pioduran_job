(function () {
  document.querySelectorAll('.st-reveal').forEach(function (button) {
    button.addEventListener('click', function () {
      const input = document.getElementById(button.dataset.target);
      const show = input.type === 'password';
      input.type = show ? 'text' : 'password';
      button.textContent = show ? 'Hide' : 'Show';
      button.setAttribute('aria-pressed', String(show));
      button.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
    });
  });
  const input = document.getElementById('id_new_password1');
  const rules = document.getElementById('stRules');
  if (!input || !rules) return;
  const checks = {
    length: v => v.length >= 8, upper: v => /[A-Z]/.test(v), lower: v => /[a-z]/.test(v),
    number: v => /[0-9]/.test(v), special: v => /[^A-Za-z0-9]/.test(v),
  };
  input.addEventListener('input', function () {
    rules.querySelectorAll('li').forEach(li => li.classList.toggle('is-met', checks[li.dataset.rule](input.value)));
  });
})();
