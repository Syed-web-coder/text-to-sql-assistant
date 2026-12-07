# Text-to-SQL Assistant (Gemini + Streamlit)

Ask a database question in plain English and get the answer. Gemini turns the question into SQL, the app checks that the query is safe, runs it on a SQLite database, and shows the results in a table.

**Example:** "Who scored above 70?" → `SELECT * FROM STUDENT WHERE MARKS > 70` → table of matching students.

## Features

- **Natural language to SQL** with Google Gemini (`gemini-2.5-flash`) using a schema-aware prompt
- **SQL validation guardrails**: only a single `SELECT` statement is allowed; `DELETE`, `DROP`, `UPDATE`, multi-statement queries and other write keywords are blocked
- **Read-only database connection**, so even a query that slips past validation can't change data
- **Output cleaning** that strips the markdown fences LLMs sometimes add around SQL
- **Clear results**: shows the generated SQL, every returned row in a table, and friendly messages for empty results or invalid SQL

## How it works

```
Question → Gemini (prompt + schema) → clean_sql → validate_sql → read-only SQLite → results table
```

## Run it

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Gemini API key (free from Google AI Studio):

```
GOOGLE_API_KEY=your_key_here
```

Create the sample database and start the app:

```bash
python sql.py
streamlit run app.py
```

Then open http://localhost:8501.

## Try these questions

- How many students are in Gen AI?
- Who scored above 70?
- What is the average mark?
- Which student has the highest marks?

## Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit app: prompt, Gemini call, SQL cleaning, validation and execution |
| `sql.py` | Creates the sample `student.db` database |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for your API key |
