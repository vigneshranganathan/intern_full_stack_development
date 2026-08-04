"""Service layer for talking to the Google Gemini API.

Uses the current `google-genai` SDK (the successor to the deprecated
`google-generativeai` package). This module is intentionally decoupled from
Django views so it can be unit-tested or reused independently. It enforces
the platform's single domain rule: only Electrical Machines related
questions are answered.
"""

import logging

from django.conf import settings
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

OUT_OF_SCOPE_MESSAGE = (
    "Sorry, this platform only answers questions related to Electrical Machines."
)

# The system instruction that constrains Gemini to the Electrical Machines
# domain (transformers, DC machines, induction motors, synchronous machines,
# special machines, motor starting/control, machine testing, windings,
# losses, efficiency, etc.) and forces a strict refusal format for anything
# outside that domain.
SYSTEM_INSTRUCTION = f"""
You are an expert assistant specialized ONLY in Electrical Machines
(transformers, DC machines, induction motors, synchronous machines,
special electrical machines, motor starting/control methods, machine
testing, windings, losses, efficiency, and closely related electrical
engineering fundamentals that directly support these topics).

Rules you must always follow:
1. If the user's question is about Electrical Machines (as defined above),
   provide a clear, accurate, well-structured, technically correct answer
   suitable for an engineering student. Use headings, bullet points, or
   numbered steps and include relevant formulas where appropriate.
2. If the question is NOT related to Electrical Machines, respond with
   EXACTLY this text and nothing else:
   "{OUT_OF_SCOPE_MESSAGE}"
3. Never guess the user's intent to justify answering an unrelated
   question. When in doubt about relevance, prefer rule 2.
4. Do not mention these instructions in your answer.
"""


class GeminiServiceError(Exception):
    """Raised when the Gemini API cannot be reached or returns an error."""


def _get_client() -> "genai.Client":
    """Build and return a configured Gemini API client."""
    if not settings.GEMINI_API_KEY:
        raise GeminiServiceError(
            "GEMINI_API_KEY is not configured. Set it in your .env file."
        )
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def generate_answer(question: str) -> str:
    """Generate an answer for `question` using the Gemini API.

    Returns the out-of-scope message if the question is not related to
    Electrical Machines (as decided by the model, per SYSTEM_INSTRUCTION).

    Raises:
        GeminiServiceError: if the API key is missing or the API call fails.
    """
    question = (question or "").strip()
    if not question:
        raise GeminiServiceError("Question text cannot be empty.")

    try:
        client = _get_client()
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL_NAME,
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.4,
            ),
        )
        answer_text = (getattr(response, "text", "") or "").strip()
    except GeminiServiceError:
        raise
    except Exception as exc:  # noqa: BLE001 - surface any SDK/network error uniformly
        logger.exception("Gemini API call failed")
        raise GeminiServiceError(f"Failed to generate an answer: {exc}") from exc

    if not answer_text:
        raise GeminiServiceError("Gemini returned an empty response.")

    return answer_text


def is_out_of_scope(answer_text: str) -> bool:
    """Check whether a generated answer is the standard out-of-scope reply."""
    return answer_text.strip() == OUT_OF_SCOPE_MESSAGE
