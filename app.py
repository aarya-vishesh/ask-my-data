import pandas as pd
import streamlit as st
import duckdb

from ask_llm import generate_sql
from safety import run_query

st.title("Ask My Data")
st.caption("Ask about 2026 ad campaign data. Runs on a local model.")

with st.form("ask"):
    question = st.text_input(
        "Your question", "Which channel had the highest spend in March?"
    )
    submitted = st.form_submit_button("Ask")

if submitted and question.strip():
    try:
        with st.spinner("Writing SQL..."):
            sql = generate_sql(question)
        try:
            columns, rows = run_query(sql)
        except duckdb.Error as error:
            with st.spinner("Fixing the query..."):
                sql = generate_sql(
                    f"{question}\nThis query failed:\n{sql}\n"
                    f"Error: {error}\nWrite a corrected query."
                )
            columns, rows = run_query(sql)
        st.code(sql, language="sql")
        st.dataframe(pd.DataFrame(rows, columns=columns), hide_index=True)
        
    except Exception as error:
        st.error(f"Could not answer that: {error}")