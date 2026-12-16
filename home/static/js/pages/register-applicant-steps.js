/* =========================================================
   STEP SYSTEM
========================================================= */

// data-start-step: 2 when the server found errors in the second step
let activeStep = Number(document.currentScript.dataset.startStep) || 1;

const totalSteps = 2;


/* =========================================================
   NAVIGATE
========================================================= */

function navigateStep(direction) {

    if (direction === 1 && !validateCurrentStep()) {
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
   VALIDATE CURRENT STEP
========================================================= */

function validateCurrentStep() {
    if (activeStep === 1 && window.validateRegistrationAccount && !window.validateRegistrationAccount()) return false;

    const currentPanel =
        document.getElementById(`step-panel-${activeStep}`);


    const fields =
        currentPanel.querySelectorAll(
            'input[required], textarea[required], select[required]'
        );


    for (let field of fields) {

        if (!field.value.trim()) {

            field.focus();

            alert(
                "Please fill out all required fields before proceeding."
            );

            return false;
        }
    }


    if (activeStep === 1) {

        const passwordInput =
            document.getElementById("password");

        const password =
            passwordInput.value;


        if (!validatePassword(password)) {

            passwordInput.focus();

            alert(
                "Please create a stronger password.\n\n" +
                "Your password must contain:\n\n" +
                "• At least 8 characters\n" +
                "• At least 1 uppercase letter\n" +
                "• At least 1 lowercase letter\n" +
                "• At least 1 number\n" +
                "• At least 1 special character"
            );

            return false;
        }
    }


    return true;
}


/* =========================================================
   RENDER STEP UI
========================================================= */

function renderStepUI() {

    for (let i = 1; i <= totalSteps; i++) {

        document
            .getElementById(`step-panel-${i}`)
            .classList
            .toggle(
                "active",
                i === activeStep
            );
    }


    const node =
        document.getElementById("indicator-1");

    const node2 =
        document.getElementById("indicator-2");


    if (activeStep === 1) {

        node.className =
            "step-node active";

        node2.className =
            "step-node";
    }

    else {

        node.className =
            "step-node completed";

        node2.className =
            "step-node active";
    }


    document
        .getElementById("btnBack")
        .style.display =
        activeStep === 1
            ? "none"
            : "inline-flex";


    document
        .getElementById("btnNext")
        .style.display =
        activeStep === totalSteps
            ? "none"
            : "inline-flex";


    document
        .getElementById("btnSubmit")
        .style.display =
        activeStep === totalSteps
            ? "inline-flex"
            : "none";
}


/* Password show / hide: js/password-toggle.js (data-toggle-password buttons) */

/* =========================================================
   PASSWORD VALIDATION
========================================================= */

function validatePassword(password) {

    const rules = {

        length:
            password.length >= 8,

        uppercase:
            /[A-Z]/.test(password),

        lowercase:
            /[a-z]/.test(password),

        number:
            /[0-9]/.test(password),

        special:
            /[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\\/;'`~]/.test(password)

    };


    updatePasswordRule(
        "rule-length",
        rules.length
    );


    updatePasswordRule(
        "rule-uppercase",
        rules.uppercase
    );


    updatePasswordRule(
        "rule-lowercase",
        rules.lowercase
    );


    updatePasswordRule(
        "rule-number",
        rules.number
    );


    updatePasswordRule(
        "rule-special",
        rules.special
    );


    const isValid =
        rules.length &&
        rules.uppercase &&
        rules.lowercase &&
        rules.number &&
        rules.special;


    const error =
        document.getElementById("passwordError");


    if (
        password.length > 0 &&
        !isValid
    ) {

        error.classList.add("show");

    }

    else {

        error.classList.remove("show");

    }


    return isValid;
}


/* =========================================================
   UPDATE PASSWORD RULE
========================================================= */

function updatePasswordRule(
    ruleId,
    valid
) {

    const rule =
        document.getElementById(ruleId);


    if (valid) {

        rule.classList.add("valid");

        rule.classList.remove("invalid");

    }

    else {

        rule.classList.remove("valid");

        rule.classList.add("invalid");

    }
}


/* =========================================================
   DOM READY
========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        const passwordInput =
            document.getElementById("password");


        if (passwordInput) {

            passwordInput.addEventListener(
                "input",
                function () {

                    validatePassword(
                        this.value
                    );

                }
            );
        }


        /* =====================================================
           PHONE NUMBER
        ===================================================== */

        const phoneInput =
            document.getElementById("phone_number");


        if (phoneInput) {

            phoneInput.addEventListener(
                "input",
                function () {

                    this.value =
                        this.value
                            .replace(/\D/g, "")
                            .slice(0, 11);

                }
            );
        }


        /* =====================================================
           FORM SUBMISSION
        ===================================================== */

        const registrationForm =
            document.getElementById(
                "registrationForm"
            );


        if (registrationForm) {

            registrationForm.addEventListener(
                "submit",
                function (event) {

                    const password =
                        document.getElementById(
                            "password"
                        ).value;


                    if (!validatePassword(password)) {

                        event.preventDefault();


                        activeStep = 1;

                        renderStepUI();


                        document
                            .getElementById("password")
                            .focus();


                        alert(
                            "Registration cannot be submitted.\n\n" +
                            "Please create a password that meets all security requirements."
                        );

                        return false;
                    }


                    /* =============================================
                       VALIDATE STEP 2
                    ============================================== */

                    const stepTwo =
                        document.getElementById(
                            "step-panel-2"
                        );


                    const requiredFields =
                        stepTwo.querySelectorAll(
                            'input[required], textarea[required], select[required]'
                        );


                    for (let field of requiredFields) {

                        if (!field.value.trim()) {

                            event.preventDefault();


                            activeStep = 2;

                            renderStepUI();


                            field.focus();


                            alert(
                                "Please complete all required fields before submitting your registration."
                            );

                            return false;
                        }
                    }


                    /* =============================================
                       PHONE VALIDATION
                    ============================================== */

                    const phone =
                        document.getElementById(
                            "phone_number"
                        ).value;


                    if (!/^09\d{9}$/.test(phone)) {

                        event.preventDefault();


                        activeStep = 2;

                        renderStepUI();


                        document
                            .getElementById("phone_number")
                            .focus();


                        alert(
                            "Please enter a valid Philippine mobile number starting with 09 and containing 11 digits."
                        );

                        return false;
                    }


                    /* =============================================
                       PREVENT DOUBLE SUBMISSION
                    ============================================== */

                    const submitButton =
                        document.getElementById(
                            "btnSubmit"
                        );


                    if (submitButton) {

                        submitButton.disabled = true;

                        submitButton.setAttribute('aria-busy', 'true');
                        submitButton.innerHTML = '<span class="registration-submit-spinner" aria-hidden="true"></span><span role="status">Submitting...</span>';
                    }

                }
            );
        }

    }
);


/* =========================================================
   FILE SELECTION
========================================================= */

function handleFileSelection(
    input,
    outputElementId
) {

    const targetOutput =
        document.getElementById(
            outputElementId
        );


    if (
        input.files &&
        input.files[0]
    ) {

        const file =
            input.files[0];


        /* =====================================================
           5 MB LIMIT
        ===================================================== */

        const maxSize =
            5 * 1024 * 1024;


        if (file.size > maxSize) {

            alert(
                "The selected file is larger than 5MB. Please choose a smaller file."
            );


            input.value = "";

            targetOutput.innerText = "";

            targetOutput.style.display =
                "none";

            return;
        }


        targetOutput.innerText =
            "Selected: " +
            file.name;


        targetOutput.style.display =
            "block";

    }

    else {

        targetOutput.style.display =
            "none";

    }

}


/* =========================================================
   INITIALIZE
========================================================= */

renderStepUI();
