import os
from google import genai
from .schemas import PitchDeckExtraction


SYSTEM_PROMPT = """
You are a careful financial and business analyst reviewing a startup pitch deck.
Extract every explicit revenue metric, user/customer metric, and funding ask.
Do not invent missing values. Preserve the metric label and time period.
Distinguish registered users from active users, customers, paying customers,
and downloads. Distinguish monthly revenue, annual revenue, and ARR.
For each metric, include the 1-based PDF page and a short supporting quote.
If a value is unclear, leave value null and explain it in notes.
Return only data matching the requested schema.
"""


def extract_metrics(pages: list[dict]) -> PitchDeckExtraction:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and add your key."
        )

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    page_text = "\n\n".join(
        f"--- PDF PAGE {p['page']} ---\n{p['text']}" for p in pages
    )
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=f"{SYSTEM_PROMPT}\n\nPITCH DECK CONTENT:\n{page_text}\n\nExtract the metrics.",
        config={
            "response_mime_type": "application/json",
            "response_schema": PitchDeckExtraction,
            "temperature": 0,
        },
    )
    if not response.text:
        raise RuntimeError("The LLM returned an empty response.")
    return PitchDeckExtraction.model_validate_json(response.text)
