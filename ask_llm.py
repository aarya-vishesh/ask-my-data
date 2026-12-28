import sys

import duckdb
import ollama

MODEL = "qwen3.5:4b"


def get_schema():
    con = duckdb.connect("ads.duckdb", read_only=True)
    rows = con.execute("""
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        ORDER BY table_name, ordinal_position
    """).fetchall()
    con.close()
    return "\n".join(f"{t}.{c} {d}" for t, c, d in rows)


def ask_llm(prompt):
    response = ollama.chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        think=False,
        options={"temperature": 0},
    )
    return response.message.content


def generate_sql(question):
    prompt = f"""You write DuckDB SQL.
Tables and columns:
{get_schema()}

channel values: Search, Social, Video, Display.
The data covers the year 2026.
Return one SELECT query only, with no explanation and no markdown.

Question: {question}"""
    sql = ask_llm(prompt).strip()
    return sql.removeprefix("```sql").removeprefix("```").removesuffix("```").strip()


if __name__ == "__main__":
    print(generate_sql(" ".join(sys.argv[1:])))