(function () {
  const input = document.getElementById('hrSearch');
  if (!input) return;
  const rows = Array.from(document.querySelectorAll('.hr-row'));
  const empty = document.querySelector('.hr-no-match');
  input.addEventListener('input', function () {
    const q = input.value.trim().toLowerCase();
    let shown = 0;
    rows.forEach(function (row) {
      const match = !q || row.textContent.toLowerCase().includes(q);
      row.hidden = !match;
      if (match) shown++;
    });
    empty.hidden = shown > 0 || rows.length === 0;
  });
})();
