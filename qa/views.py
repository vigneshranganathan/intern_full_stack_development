"""Views for the qa app: dashboard, ask question, question history."""

import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import redirect, render

from .forms import AskQuestionForm
from .gemini_service import GeminiServiceError, generate_answer
from .models import Answer, Question

logger = logging.getLogger(__name__)


def home(request):
    """Public landing page describing the platform."""
    total_questions = Question.objects.count()
    context = {"total_questions": total_questions}
    return render(request, "home.html", context)


@login_required
def dashboard(request):
    """Authenticated user's dashboard with quick stats and recent activity."""
    user_questions = Question.objects.filter(user=request.user).select_related("answer")
    context = {
        "question_count": user_questions.count(),
        "recent_questions": user_questions[:5],
    }
    return render(request, "qa/dashboard.html", context)


@login_required
def ask_question(request):
    """Handle asking a new question.

    Workflow:
    1. Validate the submitted question.
    2. Check for an existing (duplicate) question by hash - if found, reuse
       its stored answer instead of calling the Gemini API again.
    3. Otherwise, call the Gemini API, persist the Question + Answer, and
       display the result.
    """
    answer_text = None
    asked_question = None

    if request.method == "POST":
        form = AskQuestionForm(request.POST)
        if form.is_valid():
            question_text = form.cleaned_data["question"]
            question_hash = Question.compute_hash(question_text)

            # Step 1: duplicate detection (platform-wide, not just per-user).
            existing_question = (
                Question.objects.filter(question_hash=question_hash)
                .select_related("answer")
                .exclude(answer__isnull=True)
                .first()
            )

            if existing_question is not None:
                # Reuse the cached answer; still log this as the current
                # user's own question so it shows up in their history.
                asked_question = Question.objects.create(user=request.user, text=question_text)
                answer_text = existing_question.answer.text
                Answer.objects.create(
                    question=asked_question,
                    text=answer_text,
                    source="cache",
                )
                messages.info(request, "This question was already answered before — showing the saved answer.")
            else:
                try:
                    answer_text = generate_answer(question_text)
                except GeminiServiceError as exc:
                    logger.error("Gemini generation failed: %s", exc)
                    messages.error(
                        request,
                        "We couldn't generate an answer right now. Please try again in a moment.",
                    )
                    form = AskQuestionForm(initial={"question": question_text})
                    return render(request, "qa/ask_question.html", {"form": form})

                with transaction.atomic():
                    asked_question = Question.objects.create(user=request.user, text=question_text)
                    Answer.objects.create(question=asked_question, text=answer_text, source="gemini")

            form = AskQuestionForm()
        # If the form is invalid, fall through and re-render with errors.
    else:
        form = AskQuestionForm()

    context = {
        "form": form,
        "answer_text": answer_text,
        "asked_question": asked_question,
    }
    return render(request, "qa/ask_question.html", context)


@login_required
def question_history(request):
    """Paginated list of the current user's past questions and answers."""
    questions = (
        Question.objects.filter(user=request.user)
        .select_related("answer")
        .order_by("-created_at")
    )
    paginator = Paginator(questions, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "qa/history.html", {"page_obj": page_obj})
