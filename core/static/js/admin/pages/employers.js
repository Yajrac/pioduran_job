/* =========================================================
   PREVENT DOUBLE ACTIONS
========================================================= */

let actionInProgress = false;


/* =========================================================
   VIEW BUTTON
========================================================= */

function handleLinkLoading(button, event, loadingText) {

    if (actionInProgress) {

        event.preventDefault();

        return false;
    }

    actionInProgress = true;

    button.classList.add("loading");

    button.style.pointerEvents = "none";

    return true;
}


/* =========================================================
   SUSPEND / ACTIVATE
========================================================= */

const statusDialog = document.getElementById("employerStatusDialog");
const statusConfirm = document.getElementById("confirmEmployerStatus");
const statusCancel = document.getElementById("cancelEmployerStatus");
let pendingStatusLink = null;
function handleConfirmAction(button, event, confirmationMessage, loadingText) {
    event.preventDefault();
    if (actionInProgress || statusDialog.open) return false;
    pendingStatusLink = button;
    const suspend = button.classList.contains("btn-suspend");
    const company = button.closest("tr").querySelector("td:first-child > div").textContent.trim();
    document.getElementById("employerStatusTitle").textContent = suspend ? "Suspend employer?" : "Activate employer?";
    document.getElementById("employerStatusName").textContent = company;
    document.getElementById("employerStatusMessage").textContent = suspend ? "Suspend this employer account?" : "Restore this employer account to active status?";
    statusConfirm.textContent = suspend ? "Suspend Employer" : "Activate Employer";
    statusConfirm.classList.toggle("confirm-suspend", suspend);
    statusDialog.classList.toggle("status-suspending", suspend);
    statusDialog.showModal();
    return false;
}
statusCancel.addEventListener("click", () => statusDialog.close());
statusDialog.addEventListener("click", function (event) {
    if (event.target !== statusDialog) return;
    const box = statusDialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) statusDialog.close();
});
statusDialog.addEventListener("close", () => { if (!actionInProgress) pendingStatusLink = null; });
statusDialog.addEventListener("cancel", event => { if (actionInProgress) event.preventDefault(); });
statusConfirm.addEventListener("click", function () {
    if (!pendingStatusLink || actionInProgress) return;
    actionInProgress = true;
    statusConfirm.disabled = true;
    statusCancel.disabled = true;
    statusConfirm.textContent = pendingStatusLink.classList.contains("btn-suspend") ? "Suspending..." : "Activating...";
    statusDialog.setAttribute("aria-busy", "true");
    // Status changes must be POST requests with a CSRF token.
    const statusForm = document.createElement("form");
    statusForm.method = "post";
    statusForm.action = pendingStatusLink.href;
    const token = document.querySelector("input[name=csrfmiddlewaretoken]");
    if (token) statusForm.appendChild(token.cloneNode());
    document.body.appendChild(statusForm);
    statusForm.submit();
});

/* =========================================================
   DELETE
========================================================= */

const deleteDialog = document.getElementById("deleteEmployerDialog");
const confirmDelete = document.getElementById("confirmEmployerDelete");
let pendingDeleteForm = null;
function handleDeleteForm(form, event) {
    event.preventDefault();
    if (actionInProgress || deleteDialog.open) return false;
    pendingDeleteForm = form;
    document.getElementById("deleteEmployerName").textContent = form.closest("tr").querySelector("td:first-child > div").textContent.trim();
    deleteDialog.showModal();
    return false;
}
document.getElementById("cancelEmployerDelete").addEventListener("click", () => deleteDialog.close());
deleteDialog.addEventListener("click", function (event) {
    if (event.target !== deleteDialog) return;
    const box = deleteDialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) deleteDialog.close();
});
deleteDialog.addEventListener("close", () => { if (!actionInProgress) pendingDeleteForm = null; });
deleteDialog.addEventListener("cancel", event => { if (actionInProgress) event.preventDefault(); });
confirmDelete.addEventListener("click", function () {
    if (!pendingDeleteForm || actionInProgress) return;
    actionInProgress = true;
    confirmDelete.disabled = true;
    document.getElementById("cancelEmployerDelete").disabled = true;
    confirmDelete.textContent = "Deleting...";
    deleteDialog.setAttribute("aria-busy", "true");
    HTMLFormElement.prototype.submit.call(pendingDeleteForm);
});

/* =========================================================
   SEARCH
========================================================= */

const searchInput =
    document.getElementById("employerSearch");

const statusFilter = document.getElementById("employerStatusFilter");
const rows = Array.from(document.querySelectorAll(".employer-row"));
const noMatches = document.getElementById("employerNoMatches");
function filterEmployers() {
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
    document.getElementById("employerTable").dispatchEvent(new Event("table-filter-change"));
}
searchInput.addEventListener("input", filterEmployers);
statusFilter.addEventListener("change", filterEmployers);
filterEmployers();
