function toggleRow(elementId, button) {
    const content = document.getElementById(elementId);
    const open = button.getAttribute('aria-expanded') !== 'true';
    button.setAttribute('aria-expanded', String(open));
    button.querySelector('span').textContent = open ? 'Hide' : 'Details';
    content.classList.toggle('details-open', open);
    content.inert = !open;
    button.querySelector('.chevron-icon').style.transform = open ? 'rotate(180deg)' : 'rotate(0deg)';
}
