document.addEventListener("DOMContentLoaded", function () {

    function setupFileDisplay(inputId, displayId) {

        const input =
            document.getElementById(inputId);

        const display =
            document.getElementById(displayId);

        if (!input || !display) {
            return;
        }

        input.addEventListener("change", function () {

            if (
                this.files &&
                this.files.length > 0
            ) {

                display.style.display = "flex";

                const span =
                    display.querySelector("span");

                if (span) {
                    span.textContent =
                        this.files[0].name;
                }

            } else {

                display.style.display = "none";

            }

        });

    }


    setupFileDisplay(
        "resume",
        "resume-selected"
    );


    setupFileDisplay(
        "cover_letter",
        "cover-selected"
    );


    /* =====================================================
       FORM SUBMISSION
    ===================================================== */

    const form =
        document.getElementById(
            "applicationForm"
        );

    const submitButton =
        document.getElementById(
            "submitButton"
        );


    if (!form || !submitButton) {
        return;
    }


    form.addEventListener(
        "submit",
        function (event) {

            const resumeInput =
                document.getElementById(
                    "resume"
                );

            const coverLetterInput =
                document.getElementById(
                    "cover_letter"
                );


            const maxSize =
                5 * 1024 * 1024;


            // A resume may also be a photo (read with OCR); a cover letter may not.
            const allowedByField = {
                "Resume": [".pdf", ".docx", ".jpg", ".jpeg", ".png"],
                "Cover letter": [".pdf", ".docx"]
            };


            function validateFile(
                input,
                fieldName
            ) {

                if (
                    !input ||
                    !input.files ||
                    input.files.length === 0
                ) {
                    return true;
                }


                const file =
                    input.files[0];


                const extension =
                    file.name
                        .substring(
                            file.name.lastIndexOf(".")
                        )
                        .toLowerCase();


                const allowedExtensions = allowedByField[fieldName] || [".pdf", ".docx"];

                if (
                    !allowedExtensions.includes(
                        extension
                    )
                ) {

                    alert(
                        fieldName +
                        (fieldName === "Resume" ? " must be a PDF, DOCX, JPG or PNG file." : " must be a PDF or DOCX file.")
                    );

                    input.focus();

                    return false;
                }


                if (file.size > maxSize) {

                    alert(
                        fieldName +
                        " must not exceed 5 MB."
                    );

                    input.focus();

                    return false;
                }


                return true;

            }


            if (
                !validateFile(
                    resumeInput,
                    "Resume"
                )
            ) {

                event.preventDefault();

                return;
            }


            if (
                !validateFile(
                    coverLetterInput,
                    "Cover letter"
                )
            ) {

                event.preventDefault();

                return;
            }


            if (
                submitButton.dataset.submitting ===
                "true"
            ) {

                event.preventDefault();

                return;
            }


            submitButton.dataset.submitting =
                "true";


            submitButton.classList.add(
                "loading"
            );


            submitButton.disabled =
                true;


            const backButton =
                document.querySelector(
                    ".btn-back"
                );


            if (backButton) {

                backButton.style.pointerEvents =
                    "none";

                backButton.style.opacity =
                    "0.45";

            }

        }
    );

});
