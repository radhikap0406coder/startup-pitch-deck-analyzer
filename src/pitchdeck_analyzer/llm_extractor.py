
import os

from google import genai

from .schemas import PitchDeckExtraction


SYSTEM_PROMPT = """
You are a careful financial and business analyst reviewing a startup pitch deck.

Extract every explicit:
1. Revenue metric.
2. User or customer metric.
3. Funding ask.

IMPORTANT EXTRACTION RULES:

- Do not invent missing values.
- Preserve the original metric label.
- Preserve the reporting period and date.
- Include the 1-based PDF page number.
- Include a short supporting quote from the slide.
- Assign confidence as high, medium, or low.

METRIC STATUS:

Classify each metric as:
- actual: historical or currently reported performance.
- projected: forecast or expected future performance.
- target: a goal the company wants to achieve.
- unknown: when the status cannot be determined.

REVENUE:

- Distinguish monthly revenue from annual revenue.
- Distinguish ARR from historical annual revenue.
- Distinguish actual revenue from projected revenue.
- Do not treat different reporting periods as contradictory.

USER METRICS:

Identify the population type whenever possible:
- registered users
- active users
- monthly active users (MAU)
- daily active users (DAU)
- paying users
- customers
- downloads

Do not treat these populations as interchangeable.

FUNDING:

- Extract the amount and currency.
- Identify the funding round if stated.
- Preserve whether the amount is an actual raise, funding ask, or target.

If a value is unclear, leave value null and explain it in notes.

Return only data matching the requested schema.
"""


def extract_metrics(pages: list[dict]) -> PitchDeckExtraction:

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY is missing. "
            "Copy .env.example to .env and add your key."
        )

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    page_text = "\n\n".join(
        f"--- PDF PAGE {p['page']} ---\n{p['text']}"
        for p in pages
    )

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=(
            f"{SYSTEM_PROMPT}\n\n"
            f"PITCH DECK CONTENT:\n{page_text}\n\n"
            "Extract the metrics carefully."
        ),
        config={
            "response_mime_type": "application/json",
            "response_schema": PitchDeckExtraction,
            "temperature": 0,
        },
    )

    if not response.text:
        raise RuntimeError(
            "The LLM returned an empty response."
        )

    return PitchDeckExtraction.model_validate_json(
        response.text
    )
