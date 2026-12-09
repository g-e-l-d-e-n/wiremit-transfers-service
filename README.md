# Wiremit transfers service

First version of a transfers service: customers send USD to saved recipients.
The fee is 3% of the amount with a minimum of USD 2.00, and the customer pays
the amount plus the fee. Amounts must be between USD 10 and USD 1,000.

Built with Python, Flask and PostgreSQL.

## Where I focused

I focused on the **backend**: a validated API with a thorough test suite, and
a database that enforces the rules itself (constraints and a composite foreign
key). I also covered **DevOps**: Docker, docker-compose and a CI pipeline that
runs the tests and starts the full stack on every push. I did not build a web
or mobile screen (see "What I would do next").

## Run it with Docker

Requires Docker. From the project folder:

```bash
docker compose up --build
```

The API is then at http://localhost:8000. The database is created and loaded
with `db/schema.sql` and the sample data in `db/seed.sql` on first start.

Settings come from environment variables. The defaults work out of the box. To
change them, copy `.env.example` to `.env` and edit it (`.env` is never
committed). If you change the schema, run `docker compose down -v` first so
the database is rebuilt.

Quick check:

```bash
curl http://localhost:8000/health
```

## Run it without Docker

Requires Python 3.12+ and PostgreSQL.

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1   |  macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
```

Create a database and load the schema and sample data, then start the server:

```bash
psql -d transfers_dev -f db/schema.sql -f db/seed.sql
# PowerShell: $env:DATABASE_URL = "postgresql://USER:PASSWORD@localhost:5432/transfers_dev"
# bash:       export DATABASE_URL="postgresql://USER:PASSWORD@localhost:5432/transfers_dev"
flask --app app.main run
```

## Run the tests

The API tests need a PostgreSQL database whose name contains `test`. They
rebuild the schema and sample data before every test, and refuse to run on any
other database so they cannot wipe real data.

```bash
psql -c "CREATE DATABASE transfers_test"
# set DATABASE_URL to the transfers_test database, as above
python -m pytest -v
```

The fee tests need no database. The CI workflow in `.github/workflows/ci.yml`
runs the tests against a throwaway PostgreSQL and also builds and starts the
Docker stack, checking `/health`, on every push.

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | `{"status": "ok"}`, or 503 if the database cannot be reached |
| POST | `/transfers` | Body `customerId`, `recipientId`, `amount`. Validates, calculates fee and total, saves as PENDING, returns 201. Returns 400 with a clear message for invalid input |
| GET | `/transfers/{id}` | One transfer, or 404 |
| PATCH | `/transfers/{id}/cancel` | Cancels a PENDING transfer. 409 if it is not PENDING, 404 if missing |
| GET | `/customers/{id}/transfers` | A customer's transfers, newest first. Optional `?status=` filter |

Example:

```bash
curl -X POST http://localhost:8000/transfers \
  -H "Content-Type: application/json" \
  -d '{"customerId": 1, "recipientId": 1, "amount": 100}'
```

## Database and queries

- `db/schema.sql`: tables `customers`, `recipients`, `transfers`.
- `db/seed.sql`: 4 customers, 5 recipients, 11 transfers with mixed statuses and dates.
- `db/queries.sql`: the three required queries.

## Decisions I am proud of

- **The database enforces the key rule.** A composite foreign key
  `(recipient_id, customer_id)` means a transfer to another customer's
  recipient is rejected by PostgreSQL itself, even if the API had a bug.
- **Money uses `Decimal` and `NUMERIC`, never floats**, so there are no
  rounding errors. Amounts are returned as strings such as `"103.00"`.
- **Cancelling is one atomic statement** (`UPDATE ... WHERE status = 'PENDING'`),
  so two requests at the same time cannot both cancel the same transfer.

## The fee bug

The original function had four problems: the rate was `0.3` (30%) instead of
`0.03`; `fee == 2` compared instead of assigning, so the minimum never applied;
`round(fee)` dropped the cents; and it used floats for money. The fixed version
is in `app/fees.py` with tests in `tests/test_fees.py`.

## Assumptions

- The fee is rounded half-up to the cent. The total is amount + fee.
- Amount is 10 to 1,000 inclusive, with at most 2 decimal places.
- A customer that does not exist, or a recipient that does not belong to that
  customer, returns 400, as "invalid input" in the brief.
- Query (b) counts PENDING and PAID transfers and excludes FAILED and CANCELLED,
  since those earn no fee.
- `GET /customers/{id}/transfers` returns 404 for an unknown customer and 400 for
  an unknown `status` value. Results are sorted by `created_at`, newest first.
- Sample data dates are relative to when the data is loaded, so if it is loaded
  early in a month, some "this month" rows fall in the previous month.

## What I did not finish

- No web page or mobile screen that uses the API.

## What I would do next

- Add a simple web page to create and view transfers.
- Add authentication, and pagination on the list endpoint.
- Add an idempotency key on `POST /transfers` so a repeated request cannot
  create a duplicate transfer.
- Add the other status changes (PENDING to PAID or FAILED) and a database
  migration tool in place of plain SQL files.
- Run the container as a non-root user and add structured logging.