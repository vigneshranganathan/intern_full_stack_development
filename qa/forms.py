"""Forms for the qa app."""

from django import forms


class AskQuestionForm(forms.Form):
    """Form used on the Ask Question page."""

    question = forms.CharField(
        label="Your Question",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": (
                    "e.g. Explain the working principle of a 3-phase "
                    "induction motor."
                ),
            }
        ),
        min_length=5,
        max_length=2000,
        error_messages={
            "min_length": "Please enter a more descriptive question (at least 5 characters).",
            "max_length": "Your question is too long (maximum 2000 characters).",
        },
    )

    def clean_question(self):
        text = self.cleaned_data["question"].strip()
        if not text:
            raise forms.ValidationError("Question cannot be empty.")
        return text
