# Startup Pitch Deck Analyzer

An AI-assisted Python project that analyzes startup pitch deck PDFs, extracts important business and financial metrics using Google's Gemini LLM, and identifies potential numerical inconsistencies using Python-based validation rules.

## What It Does

1. **PDF Text Extraction:** Extracts selectable text from each PDF page using PyMuPDF.
2. **AI-Powered Metric Extraction:** Uses Google Gemini to identify revenue, user/customer metrics, and funding asks.
3. **Structured Data Validation:** Uses Pydantic to validate extracted metrics and classify them as actual, projected, target, or unknown.
4. **Consistency Checking:** Applies Python rules to identify potential numerical inconsistencies while considering reporting periods, metric types, funding context, and currencies.
5. **Evidence-Based Reports:** Generates structured JSON and readable Markdown reports with supporting evidence and page references.
6. **Unique Output Files:** Creates separate timestamped reports for every analysis run, preserving previous results.

> This project is a screening aid, not a fraud detector or investment recommendation. Flagged inconsistencies require manual verification against the original pitch deck.

## Project Structure

```text
startup-pitch-deck-analyzer/
│
├── samples/
│   ├── sample_startup_pitch_deck.pdf
│   └── buffer-pitch-deck.pdf
│
├── outputs/
│   ├── sample_startup_pitch_deck_<timestamp>_analysis.json
│   ├── sample_startup_pitch_deck_<timestamp>_analysis.md
│   ├── buffer-pitch-deck_<timestamp>_analysis.json
│   └── buffer-pitch-deck_<timestamp>_analysis.md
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

To analyze the Buffer pitch deck:

```bash
python -m src.pitchdeck_analyzer.main samples/buffer-pitch-deck.pdf
```

The project automatically generates a JSON report and a Markdown report inside the `outputs/` directory.

Output filenames include the input PDF name and a timestamp. This prevents a new run from overwriting previous reports.

### Custom Output Paths

You can also specify custom output locations:

```bash
python -m src.pitchdeck_analyzer.main samples/sample_startup_pitch_deck.pdf --out outputs/run.json --markdown outputs/run.md
```

## Consistency Validation Rules

The analyzer currently implements three main validation rules.

### 1. Repeated Metric Comparison

Compares repeated revenue and user metrics when their labels, reporting periods, and relevant metric contexts match.

Different dates, reporting periods, or user populations are not automatically treated as contradictions.

### 2. Funding Ask Comparison

Compares funding asks when their currencies match and there is enough context to consider them potentially related.

If one funding ask has missing round information, the analyzer can still flag a possible conflict for manual verification. Amounts in different or unspecified currencies are not compared.

### 3. Monthly Revenue vs Annualized Revenue

Annualizes monthly revenue by multiplying it by 12 and compares it with ARR or explicitly annualized revenue.

Historical annual revenue is not automatically treated as equivalent to current ARR.

A 5% tolerance is used for numerical comparisons.

## Metric Classification

The analyzer asks Gemini to classify extracted metrics as:

- **Actual:** Historical or currently reported performance.
- **Projected:** Forecast or expected future performance.
- **Target:** A future goal or business objective.
- **Unknown:** The metric's status cannot be determined.

For user metrics, the analyzer also captures population types such as registered users, active users, paying users, and downloads.

These distinctions help prevent unrelated metrics from being compared.

## Sample Decks and Outputs

The repository includes two sample pitch decks used to evaluate the analyzer.

### 1. NovaFood – Synthetic Test Deck

A synthetic startup pitch deck created specifically to test the analyzer.

It intentionally contains:

- Monthly revenue of $100,000.
- Annual revenue of $1.5 million.
- Two different funding asks: $2 million and $1.5 million.
- Registered users and monthly active users as separate populations.

**Observed analysis results:**

| Result | Output |
|---|---:|
| Total extracted metrics | 11 |
| Revenue metrics | 4 |
| User metrics | 5 |
| Funding asks | 2 |
| Potential inconsistencies flagged | 1 |
| Analysis status | REVIEW_REQUIRED |

The analyzer identified the two different funding asks as a potential inconsistency. It did not automatically treat different user populations or reporting contexts as contradictions.

### 2. Buffer – Historical Pitch Deck

A publicly available historical Buffer pitch deck.

It contains historical business metrics and future growth projections, including revenue and user growth over different dates.

**Observed analysis results:**

| Result | Output |
|---|---:|
| Total extracted metrics | 10 |
| Revenue metrics | 5 |
| User metrics | 5 |
| Funding asks | 0 |
| Potential inconsistencies flagged | 0 |
| Analysis status | NO_FLAGS_FOUND |

The analyzer extracted historical and projected figures without incorrectly flagging them simply because their values or reporting periods differed.

### Generated Reports

The `outputs/` directory contains JSON and Markdown reports generated from both sample decks.

These reports include extracted metrics, supporting evidence, page references, potential inconsistencies, and analysis limitations.

The results above are observed outputs from the tested runs. Running the project again may produce different LLM extraction results.

## Automated Testing

Run the tests using:

```bash
python -m pytest -v
```

**Latest test result: 10 passed.**

The tests cover:

- Conflicting funding asks.
- Funding asks with missing round information.
- Different funding rounds.
- Monthly revenue versus ARR mismatches.
- Repeated metrics with matching contexts.
- Different reporting periods.
- Actual versus projected metrics.
- Different user populations.
- Different or unspecified funding currencies.

The tests validate Python consistency rules without making Gemini API calls.

## Limitations

- Scanned or image-only PDFs require OCR, which is not included in this version.
- Important values displayed only inside charts or images may not be extracted.
- LLM extraction can miss or misinterpret information.
- The validation rules are heuristic and may miss inconsistencies or produce false positives.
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

*Built with Python, Gemini, Pydantic, and PyMuPDF.*