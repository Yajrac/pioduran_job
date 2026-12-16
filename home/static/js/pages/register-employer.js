// data-start-step: 2 when the server found errors in the second step
let activeStep = Number(document.currentScript.dataset.startStep) || 1;
const totalSteps = 2;


document.addEventListener("DOMContentLoaded", function () {

    const passwordInput =
        document.getElementById("password");



    const checklist =
        document.getElementById("passwordChecklist");


    const rules = {

        length:
            document.getElementById("rule-length"),

        uppercase:
            document.getElementById("rule-uppercase"),

        lowercase:
            document.getElementById("rule-lowercase"),

        number:
            document.getElementById("rule-number"),

        special:
            document.getElementById("rule-special")

    };


    /* =====================================================
       PASSWORD VALIDATION
    ====================================================== */

    passwordInput.addEventListener(
        "input",
        function () {

            const val = passwordInput.value;


            checklist.style.display = "block";


            const conditions = {

                length:
                    val.length >= 8,

                uppercase:
                    /[A-Z]/.test(val),

                lowercase:
                    /[a-z]/.test(val),

                number:
                    /\d/.test(val),

                special:
                    /[^A-Za-z0-9]/.test(val)

            };


            let allValid = true;


            for (let key in conditions) {

                const item = rules[key];

                const icon =
                    item.querySelector(".rule-icon");


                if (conditions[key]) {

                    item.className =
                        "checklist-item rule-valid";

                    icon.style.background =
                        "var(--js-primary, #2563eb)";

                    allValid = allValid;

                } else {

                    item.className =
                        "checklist-item rule-invalid";

                    icon.style.background =
                        "#e2e8f0";

                    allValid = false;

                }

            }


            if (Object.values(conditions).every(Boolean)) {

                passwordInput.style.borderColor =
                    "var(--js-primary, #2563eb)";

                passwordInput.style.boxShadow =
                    "0 0 0 3px rgba(var(--js-primary-rgb, 37, 99, 235), 0.10)";

            } else {

                passwordInput.style.borderColor =
                    "#dc2626";

                passwordInput.style.boxShadow =
                    "0 0 0 3px rgba(220, 38, 38, 0.08)";

            }

        }
    );

});


/* =========================================================
   PASSWORD VALIDATION FUNCTION
========================================================= */

function validatePasswordRules(value) {

    const passwordRegex =
        /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$/;

    return passwordRegex.test(value);

}


/* =========================================================
   STEP NAVIGATION
========================================================= */

function navigateStep(direction) {

    if (
        direction === 1 &&
        !validateCurrentStep()
    ) {
        return;
    }


    activeStep += direction;


    if (activeStep < 1) {
        activeStep = 1;
    }


    if (activeStep > totalSteps) {
        activeStep = totalSteps;
    }


    renderStepUI();

}


/* =========================================================
   STEP VALIDATION
========================================================= */

function validateCurrentStep() {
    if (window.validateEmployerStep && !window.validateEmployerStep(activeStep)) return false;

    const currentPanel =
        document.getElementById(
            `step-panel-${activeStep}`
        );


    const inputs =
        currentPanel.querySelectorAll(
            'input[required]'
        );


    for (let input of inputs) {

        if (!input.value.trim()) {

            alert(
                "Please accurately complete all required fields in this step."
            );

            input.focus();

            return false;

        }

    }


    if (activeStep === 1) {

        const passwordInput =
            document.getElementById("password");


        if (
            !validatePasswordRules(
                passwordInput.value
            )
        ) {

            alert(
                "Please make sure your password meets all the requirements."
            );

            passwordInput.focus();

            return false;

        }

    }


    return true;

}


/* =========================================================
   RENDER STEP UI
========================================================= */

function renderStepUI() {

    for (
        let i = 1;
        i <= totalSteps;
        i++
    ) {

        document
            .getElementById(
                `step-panel-${i}`
            )
            .classList.toggle(
                "active",
                i === activeStep
            );

    }


    const node1 =
        document.getElementById(
            "indicator-1"
        );

    const node2 =
        document.getElementById(
            "indicator-2"
        );


    if (activeStep === 1) {

        node1.className =
            "step-node active";

        node2.className =
            "step-node";


    } else if (activeStep === 2) {

        node1.className =
            "step-node completed";

        node2.className =
            "step-node active";

    }


    document.getElementById(
        "btnBack"
    ).style.display =
        activeStep === 1
            ? "none"
            : "inline-flex";


    document.getElementById(
        "btnNext"
    ).style.display =
        activeStep === totalSteps
            ? "none"
            : "inline-flex";


    document.getElementById(
        "btnSubmit"
    ).style.display =
        activeStep === totalSteps
            ? "inline-flex"
            : "none";

}


/* =========================================================
   INITIAL UI
========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    function () {
        renderStepUI();
    }
);
