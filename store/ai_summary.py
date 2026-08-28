"""
Helper module to fetch an AI-generated book summary using the
Google Gemini API (Google AI Studio / Vertex AI).

Set your API key in the environment variable GEMINI_API_KEY
(see .env.example) before using this feature.
"""
import os
import logging

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")


def generate_book_summary(title: str, author: str = "") -> str:
    """
    Calls the Gemini API and returns a short summary for the given book.
    Falls back to a friendly message if the API key is missing or the
    call fails, so the website never crashes because of the AI feature.
    """
    if not GEMINI_API_KEY:
        return (
            "AI summary is not available right now because the GEMINI_API_KEY "
            "has not been configured on the server. Please add your key to the "
            ".env file to enable this feature."
        )

    prompt = (
        f"Write a short, engaging 4-5 sentence summary/overview of the book "
        f"titled '{title}'"
        + (f" by {author}" if author else "")
        + ". Do not include spoilers. Keep it suitable for a bookstore product page."
    )

    try:
        import google.generativeai as genai

        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel(GEMINI_MODEL)
        response = model.generate_content(prompt)
        text = (response.text or "").strip()
        return text or "No summary could be generated for this book at the moment."
    except Exception as exc:  # pragma: no cover - network/SDK errors
        logger.warning("Gemini API call failed: %s", exc)
        return (
            "We couldn't fetch an AI summary right now. Please try again later. "
            f"(Reason: {exc.__class__.__name__})"
        )
