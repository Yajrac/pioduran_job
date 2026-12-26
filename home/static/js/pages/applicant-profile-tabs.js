// My Profile tabs (Profile / Documents / Applications). Without JavaScript every panel shows.
(() => {
    const list = document.querySelector('.ap-tabs');
    if (!list) return;
    const tabs = Array.from(list.querySelectorAll('[role="tab"]'));
    const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));
    const names = tabs.map(tab => tab.id.replace('ap-tab-', ''));

    function show(index, focus) {
        tabs.forEach((tab, i) => {
            const on = i === index;
            tab.setAttribute('aria-selected', on ? 'true' : 'false');
            tab.tabIndex = on ? 0 : -1;
            panels[i].hidden = !on;
        });
        if (focus) tabs[index].focus();
        history.replaceState(null, '', index ? '#' + names[index] : location.pathname + location.search);
    }

    tabs.forEach((tab, i) => {
        tab.addEventListener('click', () => show(i, false));
        tab.addEventListener('keydown', event => {
            const keys = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 };
            if (!(event.key in keys)) return;
            event.preventDefault();
            show((keys[event.key] + tabs.length) % tabs.length, true);
        });
    });
    list.hidden = false;
    const start = names.indexOf(location.hash.slice(1));
    show(start > 0 ? start : 0, false);
})();
