/* =========================================================
   OTP BOX FUNCTIONALITY
========================================================= */

const otpBoxes = document.querySelectorAll(".otp-box");
const hiddenOtp = document.getElementById("otp");
const otpForm = document.getElementById("otpForm");


function updateOtpValue() {

    let code = "";

    otpBoxes.forEach(function(box) {
        code += box.value;
    });

    hiddenOtp.value = code;
}


function updateBoxState(box) {

    if (box.value !== "") {
        box.classList.add("filled");
    } else {
        box.classList.remove("filled");
    }
}


otpBoxes.forEach(function(box, index) {

    /* =============================================
       INPUT
    ============================================= */

    box.addEventListener("input", function(event) {

        let value = event.target.value;

        /* Only numbers */
        value = value.replace(/[^0-9]/g, "");

        /* Keep only one digit */
        event.target.value = value.substring(0, 1);

        updateBoxState(event.target);

        updateOtpValue();


        /* Move to next box */
        if (
            value !== "" &&
            index < otpBoxes.length - 1
        ) {

            otpBoxes[index + 1].focus();

        }

    });


    /* =============================================
       KEYDOWN
    ============================================= */

    box.addEventListener("keydown", function(event) {

        /* Backspace */
        if (
            event.key === "Backspace" &&
            box.value === "" &&
            index > 0
        ) {

            otpBoxes[index - 1].focus();

            otpBoxes[index - 1].value = "";

            updateBoxState(otpBoxes[index - 1]);

            updateOtpValue();

        }


        /* Arrow Left */
        if (
            event.key === "ArrowLeft" &&
            index > 0
        ) {

            otpBoxes[index - 1].focus();

        }


        /* Arrow Right */
        if (
            event.key === "ArrowRight" &&
            index < otpBoxes.length - 1
        ) {

            otpBoxes[index + 1].focus();

        }

    });


    /* =============================================
       PASTE
    ============================================= */

    box.addEventListener("paste", function(event) {

        event.preventDefault();

        const pastedData =
            event.clipboardData
                .getData("text")
                .replace(/[^0-9]/g, "")
                .substring(0, 6);


        if (!pastedData) {
            return;
        }


        pastedData
            .split("")
            .forEach(function(digit, pastedIndex) {

                if (otpBoxes[pastedIndex]) {

                    otpBoxes[pastedIndex].value = digit;

                    updateBoxState(
                        otpBoxes[pastedIndex]
                    );

                }

            });


        updateOtpValue();


        /* Focus last entered box */
        const focusIndex =
            Math.min(
                pastedData.length,
                otpBoxes.length
            ) - 1;


        if (focusIndex >= 0) {
            otpBoxes[focusIndex].focus();
        }

    });

});


/* =========================================================
   FORM VALIDATION
========================================================= */

otpForm.addEventListener("submit", function(event) {

    updateOtpValue();

    const code = hiddenOtp.value;


    if (!/^[0-9]{6}$/.test(code)) {

        event.preventDefault();

        otpBoxes[0].focus();

        return;

    }

});


/* =========================================================
   AUTO FOCUS FIRST BOX
========================================================= */

if (otpBoxes.length > 0) {

    otpBoxes[0].focus();

}
