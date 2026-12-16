document.addEventListener(
    "DOMContentLoaded",
    function () {

        const currentPath =
            window.location.pathname;

        const menuItems =
            document.querySelectorAll(
                ".sidebar-menu-item a"
            );


        menuItems.forEach(
            function (link) {

                const href =
                    link.getAttribute("href");


                if (
                    href &&
                    href !== "#" &&
                    currentPath === href
                ) {

                    link
                        .parentElement
                        .classList
                        .add("active");

                }

            }
        );

    }
);
