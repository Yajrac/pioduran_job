document.addEventListener("DOMContentLoaded", function () {

    let actionInProgress = false;


    /* =========================================================
       VIEW BUTTON
    ========================================================= */

    window.handleView = function (button, event) {

        if (actionInProgress) {

            event.preventDefault();

            return false;
        }

        actionInProgress = true;

        button.classList.add("loading");

        return true;
    };


    /* =========================================================
       APPROVE BUTTON
    ========================================================= */

    /* =========================================================
       DELETE FORMS
    ========================================================= */

    const deleteDialog = document.getElementById("deleteJobDialog");
    const confirmDelete = document.getElementById("confirmJobDelete");
    let pendingDeleteForm = null;
    document.querySelectorAll(".delete-job-form").forEach(function (form) {
        form.addEventListener("submit", function (event) {
            event.preventDefault();
            if (actionInProgress || deleteDialog.open) return;
            pendingDeleteForm = form;
            document.getElementById("deleteJobName").textContent = form.closest("tr").querySelector("td:nth-child(4)").textContent.trim();
            deleteDialog.showModal();
        });
    });
    document.getElementById("cancelJobDelete").addEventListener("click", () => deleteDialog.close());
    deleteDialog.addEventListener("click", function (event) {
        if (event.target === deleteDialog) {
            const box = deleteDialog.getBoundingClientRect();
            if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) deleteDialog.close();
        }
    });
    deleteDialog.addEventListener("close", () => { if (!actionInProgress) pendingDeleteForm = null; });
    confirmDelete.addEventListener("click", function () {
        if (!pendingDeleteForm || actionInProgress) return;
        actionInProgress = true;
        confirmDelete.disabled = true;
        document.getElementById("cancelJobDelete").disabled = true;
        confirmDelete.textContent = "Deleting...";
        deleteDialog.setAttribute("aria-busy", "true");
        HTMLFormElement.prototype.submit.call(pendingDeleteForm);
    });
    deleteDialog.addEventListener("cancel", event => { if (actionInProgress) event.preventDefault(); });

    /* =========================================================
       SEARCH
    ========================================================= */

    const searchInput =
        document.getElementById("jobSearch");


    const statusFilter = document.getElementById("jobStatusFilter");
    const rows = Array.from(document.querySelectorAll(".job-row"));
    const noMatches = document.getElementById("jobNoMatches");

    function filterJobs() {
        const query = searchInput.value.toLowerCase().trim();
        const status = statusFilter.value;
        let visible = 0;
        rows.forEach(function (row) {
            const matches = row.textContent.toLowerCase().includes(query)
                && (!status || row.dataset.status === status);
            row.dataset.filterHidden = String(!matches);
            row.hidden = !matches;
            if (matches) visible += 1;
        });
        noMatches.hidden = rows.length === 0 || visible > 0;
        document.getElementById("jobTable").dispatchEvent(new Event("table-filter-change"));
    }

    searchInput.addEventListener("input", filterJobs);
    statusFilter.addEventListener("change", filterJobs);
    filterJobs();


    /* =========================================================
       SIDEBAR ACTIVE LINK
    ========================================================= */

    const links =
        document.querySelectorAll(
            ".sidebar-menu-item a"
        );


    links.forEach(function (link) {

        if (
            link.getAttribute("href") ===
            window.location.pathname

            ||

            link.href === window.location.href
        ) {

            link.parentElement.classList.add("active");

        }

    });

});
