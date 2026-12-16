// Back: close the tab when the viewer was opened in a new tab (so the page and
// any half-filled form behind it are still there); otherwise go back, or to a
// sensible page for this account.
(function () {
  const back = document.getElementById('dvBack');
  back.addEventListener('click', function (event) {
    event.preventDefault();
    const fallback = back.dataset.fallback || '/';
    const fromHere = document.referrer && new URL(document.referrer).origin === location.origin;
    if (history.length > 1 && fromHere) { history.back(); return; }
    if (history.length <= 1) { window.close(); }
    setTimeout(function () { location.href = fallback; }, 150);   // if the tab could not be closed
  });
})();
