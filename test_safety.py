import duckdb
import pytest

from safety import run_query


@pytest.fixture
def db(tmp_path):
    path = str(tmp_path / "test.duckdb")
    con = duckdb.connect(path)
    con.execute("CREATE TABLE t AS SELECT 1 AS x")
    con.close()
    return path


def test_select_works(db):
    assert run_query("SELECT x FROM t", db) == (["x"], [(1,)])


@pytest.mark.parametrize("sql", [
    "DROP TABLE t",
    "DELETE FROM t",
    "SELECT 1; DROP TABLE t",
    "",
])
def test_unsafe_sql_is_blocked(db, sql):
    with pytest.raises(ValueError):
        run_query(sql, db)