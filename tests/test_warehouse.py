"""Build the warehouse on a real PostgreSQL, change the source and build it again.

It uses the database configured with the DB_* variables and erases what is in it,
so it only runs when WAREHOUSE_TESTS=1.
"""

import os
import subprocess
import sys
from pathlib import Path

import psycopg2
import pytest

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "pi_m2_dbt"
QUESTIONS = PROJECT / "target" / "compiled" / "pi_m2_dbt" / "analyses" / "business_questions.sql"

pytestmark = pytest.mark.skipif(os.getenv("WAREHOUSE_TESTS") != "1", reason="set WAREHOUSE_TESTS=1 to run")


def run(*command):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


def load():
    run(sys.executable, "scripts/load_raw_data.py")


def dbt(*args):
    dbt_bin = Path(sys.executable).with_name("dbt")
    run(str(dbt_bin), *args, "--project-dir", str(PROJECT), "--profiles-dir", str(PROJECT))


@pytest.fixture(scope="module")
def sql():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"), port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "pi_m2_db"), user=os.getenv("DB_USER", "pi_m2_user"),
        password=os.getenv("DB_PASSWORD", "pi_m2_pass"),
    )
    conn.autocommit = True

    def execute(statement):
        with conn.cursor() as cursor:
            cursor.execute(statement)
            return cursor.fetchall() if cursor.description else None

    execute("DROP SCHEMA IF EXISTS dbt_dev, snapshots CASCADE")
    run(sys.executable, "scripts/generate_sample_data.py")
    load()
    dbt("build")
    yield execute
    conn.close()


REVENUE = """
    SELECT sum(f.total_line_amount) FROM dbt_dev.fact_orders f
    JOIN dbt_dev.dim_products USING (product_sk) JOIN dbt_dev.dim_users USING (user_sk)
"""


def test_revenue_matches_the_source(sql):
    assert sql(REVENUE) == sql("SELECT sum(cantidad * preciounitario) FROM detalleordenes")


def test_loading_twice_does_not_duplicate(sql):
    before = sql("SELECT count(*) FROM ordenes")
    load()
    assert sql("SELECT count(*) FROM ordenes") == before


def test_passwords_are_not_loaded(sql):
    rows = sql("SELECT column_name FROM information_schema.columns WHERE table_name = 'usuarios'")
    columns = [name for (name,) in rows]
    assert "email" in columns
    assert not any("contrase" in name for name in columns)


def test_orders_without_payment_are_not_assigned_to_a_real_method(sql):
    unpaid = sql("SELECT count(*) FROM ordenes WHERE ordenid NOT IN (SELECT ordenid FROM ordenesmetodospago)")
    reported = sql("SELECT count(DISTINCT order_id) FROM dbt_dev.fact_orders WHERE payment_method_id = -1")
    assert unpaid == reported != [(0,)]


def test_a_price_change_keeps_history_without_repeating_sales(sql):
    revenue = sql(REVENUE)
    sql("UPDATE productos SET precio = precio + 10, stock = stock - 1 WHERE productoid = 1")
    sql("UPDATE usuarios SET email = 'new@example.com' WHERE usuarioid = 1")
    dbt("build")

    assert sql("SELECT count(*) FROM dbt_dev.dim_products WHERE product_id = 1") == [(2,)]
    assert sql("SELECT count(*) FROM dbt_dev.dim_users WHERE user_id = 1") == [(2,)]
    assert sql(REVENUE) == revenue

    # An order placed after the change points to the new version
    sql("INSERT INTO ordenes VALUES (9999, 1, now() + interval '1 hour', 10, 'Pendiente')")
    sql("INSERT INTO detalleordenes VALUES (9999, 9999, 1, 1, 10)")
    dbt("build")
    versions = sql("""
        SELECT p.is_current, u.email FROM dbt_dev.fact_orders f
        JOIN dbt_dev.dim_products p USING (product_sk) JOIN dbt_dev.dim_users u USING (user_sk)
        WHERE f.order_id = 9999
    """)
    assert versions == [(True, "new@example.com")]


def test_a_stock_change_does_not_create_a_version(sql):
    before = sql("SELECT count(*) FROM dbt_dev.dim_products")
    sql("UPDATE productos SET stock = 1 WHERE productoid = 2")
    dbt("build")
    assert sql("SELECT count(*) FROM dbt_dev.dim_products") == before
    assert sql("SELECT stock FROM dbt_dev.dim_products WHERE product_id = 2 AND is_current") == [(1,)]


def test_business_questions_run(sql):
    dbt("compile")
    statements = [s for s in QUESTIONS.read_text(encoding="utf-8").split(";\n") if s.strip()]
    assert len(statements) == 9
    for statement in statements:
        assert sql(statement) is not None
