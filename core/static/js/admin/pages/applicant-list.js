document.addEventListener("DOMContentLoaded", function () {

    const selectAll =
        document.getElementById("selectAll");

    const checkboxes =
        document.querySelectorAll(".applicant-checkbox");

    const deleteButton =
        document.getElementById("deleteSelectedBtn");

    const selectionCount =
        document.getElementById("selectionCount");


    /*
    =========================================================
    UPDATE SELECTION
    =========================================================
    */

    function updateSelection() {

        const checked =
            document.querySelectorAll(
                ".applicant-checkbox:checked"
            );

        const count =
            checked.length;


        /* Update counter */

        selectionCount.textContent = count;


        /* Enable / disable delete */

        deleteButton.disabled =
            count === 0;


        /* Update select-all checkbox */

        if (visibleCheckboxes().length === 0) {

            selectAll.checked = false;
            selectAll.indeterminate = false;

            return;
        }


        if (count === 0) {

            selectAll.checked = false;
            selectAll.indeterminate = false;

        }
        else if (count === visibleCheckboxes().length) {

            selectAll.checked = true;
            selectAll.indeterminate = false;

        }
        else {

            selectAll.checked = false;
            selectAll.indeterminate = true;

        }


        /* Highlight selected rows */

        checkboxes.forEach(function (checkbox) {

            const row =
                checkbox.closest("tr");

            if (!row) {
                return;
            }

            if (checkbox.checked) {

                row.classList.add(
                    "selected-row"
                );

            } else {

                row.classList.remove(
                    "selected-row"
                );

            }

        });

    }


    /*
    =========================================================
    SELECT ALL
    =========================================================
    */

    selectAll.addEventListener(
        "change",
        function () {

            checkboxes.forEach(
                function (checkbox) {

                    checkbox.checked = !checkbox.closest("tr").hidden && selectAll.checked;

                }
            );

            updateSelection();

        }
    );


    /*
    =========================================================
    INDIVIDUAL CHECKBOX
    =========================================================
    */

    checkboxes.forEach(
        function (checkbox) {

            checkbox.addEventListener(
                "change",
                updateSelection
            );

        }
    );


    /*
    =========================================================
    INITIAL STATE
    =========================================================
    */

    const searchInput = document.getElementById("applicantSearch");
    const statusFilter = document.getElementById("applicantStatusFilter");
    const rows = Array.from(document.querySelectorAll(".applicant-row"));
    function filterApplicants() {
        const query = searchInput.value.toLowerCase().trim();
        let visible = 0;
        rows.forEach(function (row) {
            const matches = row.textContent.toLowerCase().includes(query)
                && (!statusFilter.value || row.dataset.status === statusFilter.value);
            row.dataset.filterHidden = String(!matches);
            row.hidden = !matches;
            if (matches) visible += 1;
            else row.querySelector(".applicant-checkbox").checked = false;
        });
        document.getElementById("applicantNoMatches").hidden = rows.length === 0 || visible > 0;
        document.getElementById("applicantTable").dispatchEvent(new Event("table-filter-change"));
        updateSelection();
    }
    document.getElementById("applicantTable").addEventListener("table-page-change", function () {
        checkboxes.forEach(function (checkbox) { if (checkbox.closest("tr").hidden) checkbox.checked = false; });
        updateSelection();
    });
    function visibleCheckboxes() {
        return Array.from(checkboxes).filter(checkbox => !checkbox.closest("tr").hidden);
    }
    searchInput.addEventListener("input", filterApplicants);
    statusFilter.addEventListener("change", filterApplicants);
    filterApplicants();

});


/*
=========================================================
CONFIRM DELETE
=========================================================
*/
