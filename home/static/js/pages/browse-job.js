document.addEventListener('DOMContentLoaded', function () {
    'use strict';
    const list = document.getElementById('jobList');
    const cards = Array.from(document.querySelectorAll('.bj-card'));
    const search = document.getElementById('liveSearch');
    const employer = document.getElementById('employerFilter');
    const sort = document.getElementById('sortJobs');
    const empty = document.getElementById('searchEmpty');
    const count = document.getElementById('jobsCount');
    const plural = document.getElementById('jobsPlural');
    const clearButton = document.getElementById('clearFilters');
    const dropdowns = Array.from(document.querySelectorAll('.bj-dd'));

    const checked = name => Array.from(document.querySelectorAll('input[name="' + name + '"]:checked')).map(i => i.value).filter(Boolean);

    // "For you" (matches + suggestions) or "All jobs"; visitors only have the full list.
    const tabs = Array.from(document.querySelectorAll('.bj-tab'));
    const similarHeading = document.getElementById('similarHeading');
    const searchAll = document.getElementById('searchAll');
    let tab = tabs.length ? 'foryou' : 'all';
    const inTab = card => tab === 'all' || Boolean(card.dataset.kind);

    function apply() {
        const q = (search.value || '').toLowerCase().trim();
        const cats = checked('category'), types = checked('type'), emp = employer.value;
        let shown = 0, elsewhere = 0, similar = 0;
        cards.forEach(function (card) {
            const fits = (!q || card.dataset.searchable.includes(q))
                && (!cats.length || cats.includes(card.dataset.category))
                && (!types.length || types.includes(card.dataset.type))
                && (!emp || card.dataset.company === emp);
            const ok = fits && inTab(card);
            card.hidden = !ok;
            if (ok) { shown++; if (card.dataset.kind === 'similar') similar++; }
            else if (fits) elsewhere++;
        });
        if (similarHeading) similarHeading.hidden = tab !== 'foryou' || !similar;
        if (searchAll) {
            searchAll.parentElement.hidden = !elsewhere;
            searchAll.textContent = 'Show ' + elsewhere + ' result' + (elsewhere === 1 ? '' : 's') + ' in All jobs';
        }
        count.textContent = shown;
        plural.textContent = shown === 1 ? '' : 's';
        empty.hidden = shown > 0 || cards.length === 0;
        const active = cats.length + types.length + (emp ? 1 : 0);
        clearButton.hidden = !active;
        labels(cats, types, emp);
    }

    function order() {
        const key = sort.value;
        const value = {
            match: c => Number(c.dataset.rank),
            newest: c => -Number(c.dataset.posted),
            closing: c => { const d = Number(c.dataset.daysLeft); return d < 0 ? 1e6 + d : d; },
            salary: c => -Number(c.dataset.salary),
        }[key];
        const sorted = cards.slice().sort((a, b) => value(a) - value(b));
        if (tab === 'foryou') {          // matches stay above the suggestions
            sorted.filter(c => c.dataset.kind !== 'similar').forEach(c => list.appendChild(c));
            list.appendChild(similarHeading);
            sorted.filter(c => c.dataset.kind === 'similar').forEach(c => list.appendChild(c));
        } else sorted.forEach(c => list.appendChild(c));
    }

    function showTab(name) {
        tab = name;
        tabs.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.tab === name)));
        document.getElementById('forYouNote').hidden = name !== 'foryou';
        sort.value = name === 'foryou' ? 'match' : 'newest';
        // the numbers in the Category list follow the open tab
        document.querySelectorAll('input[name="category"]').forEach(function (input) {
            input.closest('label').querySelector('em').textContent =
                cards.filter(c => inTab(c) && (!input.value || c.dataset.category === input.value)).length;
        });
        order();
        apply();
    }
    tabs.forEach(b => b.addEventListener('click', () => showTab(b.dataset.tab)));
    if (searchAll) searchAll.addEventListener('click', () => showTab('all'));

    function clearAll() {
        document.querySelectorAll('.bj-dds input[type="checkbox"]').forEach(i => { i.checked = false; });
        document.querySelector('input[name="category"][value=""]').checked = true;
        employer.value = '';
        search.value = '';
        apply();
        search.focus();
    }

    search.addEventListener('input', apply);
    employer.addEventListener('change', apply);
    sort.addEventListener('change', order);
    document.querySelectorAll('.bj-dds input[type="checkbox"], .bj-dds input[type="radio"]').forEach(i => i.addEventListener('change', apply));
    document.getElementById('clearFilters').addEventListener('click', clearAll);
    document.querySelectorAll('[data-clear]').forEach(b => b.addEventListener('click', clearAll));

    // ---------- keyword suggestions while typing ----------
    const box = document.getElementById('searchSuggest');
    const GROUPS = [['title', 'Job title'], ['skill', 'Skill'], ['company', 'Company'], ['location', 'Location']];
    const pool = { title: new Map(), skill: new Map(), company: new Map(), location: new Map() };
    function add(group, text) {
        text = (text || '').replace(/\s+/g, ' ').trim();
        if (text.length < 2) return;
        const key = text.toLowerCase();
        const item = pool[group].get(key) || { text: text, count: 0 };
        item.count++;
        pool[group].set(key, item);
    }
    function place(text) {
        // "Purok 2, Barangay Caratagan, Pio Duran, Albay" -> "Barangay Caratagan"
        const parts = (text || '').split(',').map(s => s.trim()).filter(Boolean);
        return parts.find(s => /^(barangay|brgy\.?)\s/i.test(s)) || parts[0] || '';
    }
    cards.forEach(function (card) {
        add('title', card.dataset.title);
        add('company', card.dataset.companyName);
        add('location', place(card.dataset.location));
        new Set((card.dataset.skills || '').split(/[,;\n]+/).map(s => s.trim().toLowerCase()).filter(Boolean))
            .forEach(s => add('skill', s.charAt(0).toUpperCase() + s.slice(1)));
    });

    let options = [], active = -1;
    const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    function mark(text, q) {
        const i = text.toLowerCase().indexOf(q);
        if (i < 0) return esc(text);
        return esc(text.slice(0, i)) + '<mark>' + esc(text.slice(i, i + q.length)) + '</mark>' + esc(text.slice(i + q.length));
    }
    function closeSuggest() {
        box.hidden = true; box.innerHTML = ''; options = []; active = -1;
        search.setAttribute('aria-expanded', 'false');
        search.removeAttribute('aria-activedescendant');
    }
    function showSuggest() {
        const q = (search.value || '').toLowerCase().trim();
        if (q.length < 2) { closeSuggest(); return; }
        let html = '', left = 8, n = 0;
        options = [];
        GROUPS.forEach(function ([group, label]) {
            if (left <= 0) return;
            const hits = Array.from(pool[group].values())
                .filter(item => item.text.toLowerCase().includes(q))
                .sort((a, b) => (b.text.toLowerCase().startsWith(q) - a.text.toLowerCase().startsWith(q)) || b.count - a.count || a.text.localeCompare(b.text))
                .slice(0, Math.min(3, left));
            if (!hits.length) return;
            left -= hits.length;
            html += '<div class="bj-suggest-group" role="presentation">' + label + '</div>';
            hits.forEach(function (item) {
                const id = 'suggest-' + n++;
                options.push(item.text);
                html += '<div class="bj-suggest-item" role="option" id="' + id + '" aria-selected="false" data-value="' + esc(item.text) + '">'
                     + '<span>' + mark(item.text, q) + '</span><em>' + item.count + ' job' + (item.count === 1 ? '' : 's') + '</em></div>';
            });
        });
        if (!options.length) html = '<p class="bj-suggest-empty">No matching keywords.</p>';
        box.innerHTML = html; box.hidden = false; active = -1;
        search.setAttribute('aria-expanded', 'true');
        search.removeAttribute('aria-activedescendant');
    }
    function highlight(index) {
        const items = box.querySelectorAll('.bj-suggest-item');
        if (!items.length) return;
        active = (index + items.length) % items.length;
        items.forEach((el, i) => el.setAttribute('aria-selected', String(i === active)));
        search.setAttribute('aria-activedescendant', items[active].id);
        items[active].scrollIntoView({ block: 'nearest' });
    }
    function choose(value) {
        search.value = value;
        closeSuggest();
        apply();
    }
    search.addEventListener('input', showSuggest);
    search.addEventListener('focus', showSuggest);
    search.addEventListener('keydown', function (event) {
        if (event.key === 'ArrowDown') { event.preventDefault(); if (box.hidden) showSuggest(); highlight(active + 1); }
        else if (event.key === 'ArrowUp') { event.preventDefault(); highlight(active - 1); }
        else if (event.key === 'Enter') { if (active >= 0) { event.preventDefault(); choose(options[active]); } else closeSuggest(); }
        else if (event.key === 'Escape') { if (!box.hidden) { event.preventDefault(); closeSuggest(); } }
    });
    box.addEventListener('mousedown', event => event.preventDefault());   // keep focus in the input
    box.addEventListener('click', function (event) {
        const item = event.target.closest('.bj-suggest-item');
        if (item) choose(item.dataset.value);
    });
    search.addEventListener('blur', closeSuggest);

    // ---------- filter dropdowns: label shows the choice, one open at a time ----------
    function labels(cats, types, emp) {
        const text = (name, fallback) => {
            const el = document.querySelector('.bj-dd[data-dd="' + name + '"]');
            const label = el.querySelector('.bj-dd-label');
            label.textContent = fallback;
            el.classList.toggle('is-set', fallback !== label.dataset.empty);
        };
        document.querySelectorAll('.bj-dd-label').forEach(l => { if (!l.dataset.empty) l.dataset.empty = l.textContent; });
        const catInput = document.querySelector('input[name="category"]:checked');
        text('category', cats.length ? catInput.nextElementSibling.textContent : 'Category');
        const typeNames = types.map(v => document.querySelector('input[name="type"][value="' + v + '"]').nextElementSibling.textContent);
        text('type', typeNames.length === 0 ? 'Job type' : typeNames.length === 1 ? typeNames[0] : 'Job type (' + typeNames.length + ')');
        text('employer', emp ? employer.options[employer.selectedIndex].text.replace(/\s*\(\d+\)$/, '') : 'Employer');
    }
    dropdowns.forEach(function (dd) {
        dd.addEventListener('toggle', function () {
            if (dd.open) dropdowns.forEach(other => { if (other !== dd) other.open = false; });
        });
    });
    // picking a category closes its list
    document.querySelectorAll('input[name="category"]').forEach(i => i.addEventListener('change', () => { i.closest('.bj-dd').open = false; }));
    employer.addEventListener('change', () => { employer.closest('.bj-dd').open = false; });
    document.addEventListener('click', function (event) {
        if (!event.target.closest('.bj-dd')) dropdowns.forEach(dd => { dd.open = false; });
    });
    document.addEventListener('keydown', function (event) {
        if (event.key !== 'Escape') return;
        const open = dropdowns.find(dd => dd.open);
        if (open) { open.open = false; open.querySelector('summary').focus(); }
    });
    if (tabs.length) showTab('foryou'); else apply();
});
