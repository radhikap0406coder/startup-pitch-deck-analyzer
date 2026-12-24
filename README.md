# Startup Pitch Deck Analyzer

An AI-assisted Python project that analyzes startup pitch deck PDFs, extracts important business and financial metrics using Google's Gemini LLM, and identifies potential numerical inconsistencies using Python-based validation rules.

## What It Does

1. **PDF Text Extraction:** Extracts selectable text from each PDF page using PyMuPDF.
2. **AI-Powered Metric Extraction:** Uses Google Gemini to identify revenue, user/customer metrics, and funding asks.
3. **Structured Data Validation:** Uses Pydantic to validate extracted metrics.
4. **Consistency Checking:** Applies deterministic Python rules to identify potential numerical inconsistencies.
5. **Report Generation:** Generates structured JSON and readable Markdown reports with evidence and page references.

> This project is a screening aid, not a fraud detector or investment recommendation. Flagged inconsistencies require manual verification against the original pitch deck.

## Project Structure

```text
startup-pitch-deck-analyzer/
│
├── samples/
│   ├── sample_startup_pitch_deck.pdf
│   └── PitchExampleAirBNB.pdf
│
├── outputs/
│   ├── sample_analysis.json
│   └── sample_analysis.md
│
├── src/
│   └── pitchdeck_analyzer/
│       ├── __init__.py
│       ├── schemas.py
│       ├── pdf_extractor.py
│       ├── llm_extractor.py
│       ├── consistency.py
│       ├── report.py
│       └── main.py
│
├── tests/
│   └── test_consistency.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Tech Stack

- **Python** – Core programming language
- **PyMuPDF** – PDF text extraction
- **Google Gemini (Google Gen AI SDK)** – AI-powered metric extraction
- **Pydantic** – Structured data validation
- **python-dotenv** – Environment variable management
- **pytest** – Automated testing
- **JSON and Markdown** – Report generation

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/radhikap0406coder/startup-pitch-deck-analyzer.git
cd startup-pitch-deck-analyzer
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Copy `.env.example` to `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-2.5-flash
```

Use a Gemini model ID available to your account. Never commit your `.env` file or expose your API key.

## Run the Project

From the project root, run:

```bash
python -m src.pitchdeck_analyzer.main samples/sample_startup_pitch_deck.pdf
```

The project generates:

- `outputs/analysis.json`
- `outputs/analysis.md`

### Custom Output Paths

You can also specify custom output locations:

```bash
python -m src.pitchdeck_analyzer.main samples/sample_startup_pitch_deck.pdf --out outputs/run.json --markdown outputs/run.md
```

## Consistency Validation Rules

The project currently implements three main validation rules:

### 1. Repeated Metric Comparison

Compares repeated occurrences of the same metric label and flags differences exceeding a 5% tolerance.

### 2. Funding Ask Comparison

Compares funding amounts pairwise, even when different labels are used. Funding asks in different currencies are not compared.

### 3. Monthly Revenue vs Annualized Revenue

Multiplies monthly revenue by 12 and compares the result with stated ARR or annual revenue. Differences exceeding 5% are flagged for review.

**Important:** An annualized revenue run rate is not necessarily equal to historical annual revenue. The findings should be interpreted in context.

User metrics are extracted with their labels, but different populations, such as registered users, monthly active users, paying users, and downloads, are not automatically compared.

## Sample Deck and Sample Output

The repository includes a synthetic startup pitch deck created specifically to test the analyzer.

It intentionally contains:

- Monthly revenue of $100,000, implying a $1.2 million annualized run rate.
- A separate annual revenue statement of $1.5 million.
- Two different funding asks: $2 million and $1.5 million.
- Registered users and monthly active users as separate populations.

The sample output files demonstrate the report structure and example validation results.

Run the project with your own Gemini API key to generate a fresh analysis.

## Automated Testing

Run the tests using:

```bash
python -m pytest -v
```

The tests validate the consistency-checking logic using predefined examples.

## Limitations

- Scanned or image-only PDFs require OCR, which is not included in this version.
- Important values displayed only inside charts or images may not be extracted.
- LLM extraction can miss or misinterpret information.
- Potential inconsistencies do not establish fraud or misrepresentation.
- Every finding should be manually verified against the original slide and its context.

## Future Improvements

- OCR support for scanned pitch decks.
- Chart and image-based metric extraction.
- Configurable validation thresholds.
- Streamlit-based user interface.
- PDF report export.
- Additional financial consistency checks.

---

