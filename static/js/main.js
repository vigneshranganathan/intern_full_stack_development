/**
 * main.js — Electrical Machines Q&A Platform
 * Handles: Bootstrap form validation, Ask Question loading state,
 * and a live character counter on the question textarea.
 */
(function () {
    "use strict";

    // Bootstrap-style client-side validation for any form with .needs-validation
    const forms = document.querySelectorAll(".needs-validation");
    Array.prototype.slice.call(forms).forEach(function (form) {
        form.addEventListener(
            "submit",
            function (event) {
                if (!form.checkValidity()) {
                    event.preventDefault();
                    event.stopPropagation();
                }
                form.classList.add("was-validated");
            },
            false
        );
    });

    // Ask Question page: show a loading state while Gemini generates the answer.
    const askForm = document.getElementById("askQuestionForm");
    if (askForm) {
        const submitBtn = document.getElementById("askSubmitBtn");
        const loadingEl = document.getElementById("answerLoading");

        askForm.addEventListener("submit", function () {
            if (askForm.checkValidity()) {
                if (submitBtn) {
                    submitBtn.disabled = true;
                    submitBtn.innerHTML =
                        '<span class="spinner-border spinner-border-sm me-2"></span>Generating answer…';
                }
                if (loadingEl) {
                    loadingEl.style.display = "block";
                }
            }
        });
    }

    // Live character counter for the question textarea.
    const questionField = document.getElementById("id_question");
    const counterEl = document.getElementById("questionCharCount");
    if (questionField && counterEl) {
        const maxLen = questionField.getAttribute("maxlength") || 2000;
        const updateCount = function () {
            counterEl.textContent = questionField.value.length + " / " + maxLen;
        };
        questionField.addEventListener("input", updateCount);
        updateCount();
    }

  // Render Markdown + LaTeX math inside all AI-answer blocks on the page
    function renderAllAnswers() {
    document.querySelectorAll(".ai-answer").forEach(function (el) {
        const dataScriptId = el.id.replace("answerBox", "answer-data");
        const dataEl = document.getElementById(dataScriptId);
        if (!dataEl) return;

        const rawText = JSON.parse(dataEl.textContent);

        el.innerHTML = marked.parse(rawText);

        if (typeof renderMathInElement !== "undefined") {
            renderMathInElement(el, {
                delimiters: [
                    { left: "$$", right: "$$", display: true },
                    { left: "$", right: "$", display: false },
                    { left: "\\(", right: "\\)", display: false },
                    { left: "\\[", right: "\\]", display: true }
                ],
                throwOnError: false
            });
        }
    });
}

document.addEventListener("DOMContentLoaded", renderAllAnswers);
    // ▲▲▲ END OF NEW BLOCK ▲▲▲

})();