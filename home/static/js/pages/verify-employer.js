/* =========================================================
   OTP FUNCTIONALITY
========================================================= */

const otpBoxes = document.querySelectorAll(".otp-box");
const hiddenOtp = document.getElementById("otp");
const verificationForm =
    document.getElementById("verificationForm");


/* =========================================================
   UPDATE HIDDEN OTP
========================================================= */

function updateOtp() {

    let code = "";

    otpBoxes.forEach(function(box) {

        code += box.value;

    });

    hiddenOtp.value = code;
}


/* =========================================================
   UPDATE BOX STYLE
========================================================= */

function updateBoxState(box) {

    if (box.value !== "") {

        box.classList.add("filled");

    } else {

        box.classList.remove("filled");

    }
}


/* =========================================================
   BOX EVENTS
========================================================= */

otpBoxes.forEach(function(box, index) {


    /* =====================================================
       INPUT
    ====================================================== */

    box.addEventListener("input", function(event) {

        let value = event.target.value;

        value = value.replace(/[^0-9]/g, "");

        event.target.value = value.substring(0, 1);

        updateBoxState(event.target);

        updateOtp();


        /* Move to next box */

        if (
            value !== "" &&
            index < otpBoxes.length - 1
        ) {

            otpBoxes[index + 1].focus();

        }

    });


    /* =====================================================
       KEYDOWN
    ====================================================== */

    box.addEventListener("keydown", function(event) {


        /* Backspace */

        if (
            event.key === "Backspace" &&
            box.value === "" &&
            index > 0
        ) {

            otpBoxes[index - 1].value = "";

            updateBoxState(
                otpBoxes[index - 1]
            );

            otpBoxes[index - 1].focus();

            updateOtp();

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


    /* =====================================================
       PASTE
    ====================================================== */

    box.addEventListener("paste", function(event) {

        event.preventDefault();

        const pastedCode =
            event.clipboardData
                .getData("text")
                .replace(/[^0-9]/g, "")
                .substring(0, 6);


        if (!pastedCode) {
            return;
        }


        pastedCode
            .split("")
            .forEach(function(digit, digitIndex) {

                if (otpBoxes[digitIndex]) {

                    otpBoxes[digitIndex].value =
                        digit;

                    updateBoxState(
                        otpBoxes[digitIndex]
                    );

                }

            });


        updateOtp();


        const lastIndex =
            Math.min(
                pastedCode.length,
                otpBoxes.length
            ) - 1;


        if (lastIndex >= 0) {

            otpBoxes[lastIndex].focus();

        }

    });

});


/* =========================================================
   FORM SUBMIT
========================================================= */

verificationForm.addEventListener(
    "submit",
    function(event) {

        updateOtp();

        const code = hiddenOtp.value;


        if (!/^[0-9]{6}$/.test(code)) {

            event.preventDefault();

            otpBoxes[0].focus();

        }

    }
);


/* =========================================================
   AUTO FOCUS
========================================================= */

if (otpBoxes.length > 0) {

    otpBoxes[0].focus();

}
