document.addEventListener("DOMContentLoaded", function () {
    const navToggle = document.getElementById("navToggle");
    const navMenu = document.getElementById("navMenu");

    if (!navToggle || !navMenu) {
        return;
    }

    navToggle.setAttribute("aria-expanded", "false");

    const navClose = document.getElementById("navClose");
    const backdrop = document.getElementById("navBackdrop");
    const pageContent = document.querySelectorAll("main, footer");

    function syncMenu(isOpen) {
        document.body.classList.toggle("nav-open", isOpen);
        navToggle.setAttribute("aria-expanded", String(isOpen));
        navToggle.disabled = isOpen;
        pageContent.forEach(element => { element.inert = isOpen; });
        if (isOpen) navClose.focus();
    }

    function closeMenu() {
        const wasOpen = navMenu.classList.contains("show");
        navMenu.classList.remove("show");
        syncMenu(false);
        if (wasOpen) navToggle.focus();
    }

    function toggleMenu(event) {
        event.stopPropagation();

        const isOpen = navMenu.classList.toggle("show");

        syncMenu(isOpen);
    }

    navToggle.addEventListener("click", toggleMenu);
    navClose.addEventListener("click", closeMenu);


    navMenu.addEventListener("click", function (event) {
        const link = event.target.closest("a");

        if (link) {
            closeMenu();
        }
    });

    document.addEventListener("keydown", function (event) {
        if (!navMenu.classList.contains("show")) return;
        if (event.key === "Escape") {
            closeMenu();
        }
        if (event.key === "Tab") {
            const items = navMenu.querySelectorAll("a[href], button");
            const first = items[0];
            const last = items[items.length - 1];
            if (event.shiftKey && document.activeElement === first) {
                event.preventDefault(); last.focus();
            } else if (!event.shiftKey && document.activeElement === last) {
                event.preventDefault(); first.focus();
            }
        }
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth > 768) {
            closeMenu();
        }
    });
});
