# Resume-JD Match Scorer

An NLP tool that scores how well a resume matches a job description.
No LLMs. No external APIs. Pure TF-IDF and skill extraction from scratch.

## How it works

1. **Text preprocessing** — cleaning, tokenization, stopword removal
2. **Skill extraction** — matches against a curated database of 100+ tech skills using n-gram matching
3. **TF-IDF vectorization** — converts both documents into weighted term vectors
4. **Cosine similarity** — measures directional similarity between the two vectors
5. **Weighted scoring** — `(TF-IDF similarity × 0.6) + (skill match rate × 0.4)`

## Project Structure

```
resume-matcher/
├── src/
│   ├── __init__.py
│   ├── preprocessor.py      ← text cleaning + tokenization + bigrams
│   ├── skill_extractor.py   ← n-gram skill matching against skills DB
│   ├── vectorizer.py        ← TF-IDF + cosine similarity (core ML)
│   └── scorer.py            ← orchestrates full pipeline
├── data/
│   └── skills_database.py   ← 100+ skills in 6 categories + soft skills
├── app.py                   ← Flask API (GET /health, POST /analyze)
├── frontend/
│   └── index.html           ← dark UI, no frameworks
└── requirements.txt
```

## Run

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## API

**POST /analyze**
```json
{ "resume": "...", "jd": "..." }
```

Returns:
- `overall_score` — weighted match score (0–100%)
- `match_label` — Excellent / Good / Moderate / Weak / Poor
- `tfidf_similarity` — TF-IDF cosine similarity %
- `skill_match_rate` — % of JD skills found in resume
- `skills.matched` — skills in both
- `skills.missing` — skills in JD but not resume ← most important
- `tfidf.jd_keywords_missing_from_resume` — top JD keywords absent from resume
- `suggestions` — actionable improvement tips
