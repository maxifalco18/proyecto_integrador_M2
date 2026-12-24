# E-commerce Data Warehouse — PostgreSQL and dbt

[![CI](https://github.com/maxifalco18/proyecto_integrador_M2/actions/workflows/ci.yml/badge.svg)](https://github.com/maxifalco18/proyecto_integrador_M2/actions/workflows/ci.yml)
![dbt](https://img.shields.io/badge/dbt-Postgres-FF694B?logo=dbt&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)

Star schema for an online store, built with dbt on PostgreSQL. It answers questions about sales, payments, customers and stock, and keeps the history of prices and customers, so past sales are always reported with the data that was valid at the time.

> Portfolio project (Henry Data Engineering Bootcamp, Module 2). The course data is not included: a script generates a small synthetic data set with the same structure.

## Architecture

```mermaid
flowchart LR
    CSV["CSV files"] -->|Python, one transaction| RAW[("Raw tables")]
    RAW --> STG["Staging<br/>names and types"]
    STG --> INT["Intermediate<br/>order and payment logic"]
    STG --> SNAP[("Snapshots<br/>SCD Type 2")]
    SNAP --> DIM["Dimensions"]
    STG --> DIM
    INT --> FACT["fact_orders"]
    DIM --> FACT
    FACT --> Q["Business questions"]
    DIM --> Q
```

The tables and the rules for each attribute are in [`docs/data_model.md`](docs/data_model.md).

## Design decisions

- **Sales join the right version.** When a price changes, `dim_products` gets a second row for the same product. `fact_orders` points to the version that was valid on the order date, so a price change never counts a sale twice.
- **Totals are checked against the source.** A dbt test compares the report with the raw order lines and fails if a join loses or repeats rows.
- **Unknown stays unknown.** Orders without a recorded payment go to "Sin pago registrado" instead of a real payment method.
- **All or nothing loads.** Raw data is replaced in one transaction. A missing file or an invalid row stops the load and leaves the previous data in place.
- **No passwords in the warehouse.** The source has a password column, and the loader drops it.

## Run it

You need Docker and Python 3.11.

```bash
docker compose up -d --wait
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/generate_sample_data.py
python scripts/load_raw_data.py
cd pi_m2_dbt
dbt build --profiles-dir .
```

`dbt build` runs models, snapshots and tests in the right order. To see the history work, change a price and build again:

```bash
docker compose exec postgres psql -U pi_m2_user pi_m2_db -c "UPDATE productos SET precio = precio * 1.1 WHERE productoid = 1"
dbt build --profiles-dir .
```

The answers to the business questions are in [`analyses/business_questions.sql`](pi_m2_dbt/analyses/business_questions.sql). Run `dbt compile --profiles-dir .` to get plain SQL in `target/compiled/`.

## Tests

CI starts a PostgreSQL, builds the warehouse, changes a price, an email and the stock, builds it again and checks that revenue stays the same. To run it on the local database, which **erases its content**:

```bash
pip install -r requirements-dev.txt
WAREHOUSE_TESTS=1 pytest -v
```

## License

[MIT](LICENSE)
