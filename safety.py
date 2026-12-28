import duckdb


def run_query(sql, db_path="ads.duckdb", max_rows=100):
    statements = duckdb.extract_statements(sql)
    if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
        raise ValueError("Only a single SELECT query is allowed.")

    con = duckdb.connect(
        db_path, read_only=True, config={"enable_external_access": False}
    )
    try:
        result = con.execute(sql)
        columns = [col[0] for col in result.description]
        return columns, result.fetchmany(max_rows)
    finally:
        con.close()