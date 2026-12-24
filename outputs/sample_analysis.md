# Pitch Deck Analysis: NovaFood

**Source:** `sample_startup_pitch_deck.pdf`  
**Status:** REVIEW_REQUIRED  
**Metrics extracted:** 9  
**Potential inconsistencies:** 2

## Extracted metrics

### Revenue
- Monthly revenue: **$100,000** (page 3)
- FY 2026 annual revenue: **$1,500,000** (page 4)
- ARR: **$1,200,000** (page 4)

### Users
- Registered users: **50,000** (pages 3 and 6)
- Monthly active users: **45,000** (pages 3 and 6)

### Funding ask
- **$2,000,000** (page 5)
- **$1,500,000** (page 6)

## Potential inconsistencies

### HIGH — Conflicting funding ask
- Page 5: $2,000,000 — “We are raising $2,000,000 to expand operations.”
- Page 6: $1,500,000 — “Funding ask: $1,500,000”

The deck contains two different funding amounts. Confirm the intended raise.

### MEDIUM — Revenue run-rate mismatch
- Page 3: $100,000 monthly revenue.
- Page 4: $1,500,000 FY 2026 annual revenue.
- $100,000 × 12 = $1,200,000, which differs from the stated FY 2026 annual revenue by 20%.

This may be explainable by historical revenue growth or differing reporting periods; it should be reviewed rather than automatically treated as an error. The stated $1.2M ARR is consistent with the current monthly revenue.

## Metrics not flagged
Registered users (50,000) and monthly active users (45,000) are different user populations, so the tool does not label them as conflicting values.

## Limitations
This is a deterministic illustrative fixture output to demonstrate the report format and validation rules. It is not claimed to be a live Gemini API response. Run the application with a Gemini API key to produce a fresh LLM-backed report. All findings require human verification.
