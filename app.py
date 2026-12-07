# Text-to-SQL assistant: ask a question in plain English, Gemini writes the SQL,
# the app checks it is a safe read-only query, runs it, and shows the results.
import os
import re
import sqlite3

import google.generativeai as genai
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

DB_PATH = "student.db"
MODEL_NAME = "gemini-2.5-flash"

PROMPT = """
You are an expert AI assistant that converts natural language questions into SQL queries.

The SQLite database has one table named STUDENT with these columns:
- NAME (VARCHAR)
- CLASS (VARCHAR)
- SECTION (VARCHAR)
- MARKS (INT)

Rules:
1. Output ONLY the SQL query.
2. Do NOT include explanations, comments, markdown, or backticks.
3. Use correct SQLite syntax.
4. Use WHERE clauses when filtering is required.
5. Use aggregate functions (COUNT, AVG, MAX, MIN, SUM) when needed.
6. Only generate SELECT statements.

Example: "How many students are in Gen AI?" -> SELECT COUNT(*) FROM STUDENT WHERE CLASS = 'Gen AI';
"""

BLOCKED = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|TRUNCATE|ATTACH|DETACH|PRAGMA|VACUUM)\b",
    re.IGNORECASE,
)


def get_gemini_response(question: str) -> str:
    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content([PROMPT, question])
    return response.text


def clean_sql(raw: str) -> str:
    """Strip markdown fences and whitespace the model sometimes adds."""
    sql = re.sub(r"```(?:sql)?", "", raw, flags=re.IGNORECASE).strip()
    return sql.rstrip(";").strip()


def validate_sql(sql: str) -> None:
    """Allow only a single read-only SELECT statement."""
    if not sql:
        raise ValueError("The model returned an empty query.")
    if ";" in sql:
        raise ValueError("Only one SQL statement is allowed.")
    if not re.match(r"^\s*(SELECT|WITH)\b", sql, re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")
    if BLOCKED.search(sql):
        raise ValueError("The query contains a blocked keyword.")


def run_query(sql: str, db: str = DB_PATH) -> pd.DataFrame:
    """Run the query on a read-only connection and return every row."""
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        return pd.read_sql_query(sql, conn)
    finally:
        conn.close()


# ── Streamlit page ──────────────────────────────────────────────
st.set_page_config(page_title="Text-to-SQL Assistant", page_icon="🗄️")
st.title("🗄️ Text-to-SQL Assistant")
st.caption("Ask a question in plain English. Gemini writes the SQL, and the app runs it safely.")

question = st.text_input("Your question:", placeholder="e.g. Who scored above 70?", key="input")
submit = st.button("Generate SQL and run")

if submit:
    if not question.strip():
        st.warning("Please type a question first.")
    else:
        try:
            with st.spinner("Generating SQL..."):
                sql = clean_sql(get_gemini_response(question))
            st.subheader("Generated SQL")
            st.code(sql, language="sql")
            validate_sql(sql)
            results = run_query(sql)
            st.subheader(f"Results ({len(results)} row{'' if len(results) == 1 else 's'})")
            if results.empty:
                st.info("The query ran but returned no rows.")
            else:
                st.dataframe(results, use_container_width=True)
        except ValueError as e:
            st.error(f"Blocked: {e}")
        except sqlite3.Error as e:
            st.error(f"The generated SQL could not run: {e}")
        except Exception as e:
            st.error(f"Something went wrong: {e}")
