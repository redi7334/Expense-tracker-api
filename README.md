# Expense Tracker API

A REST API for recording income and expenses and reporting on them. Built with Django REST Framework, PostgreSQL and Docker.

## Features

- Create, read, update and delete categories and transactions
- Income and expense totals, averages and net balance, with optional date filters
- Totals by category, sorted in either direction
- Monthly totals for a given year
- CSV export with a monthly summary, using pandas
- Tests for the three analytics endpoints

## Tech stack

Python 3.12, Django 5.1, Django REST Framework, PostgreSQL 17, pandas, Docker Compose

## Getting started

You need [Docker](https://www.docker.com/) installed and running.

```bash
git clone https://github.com/redi7334/Expense-tracker-api.git
cd Expense-tracker-api
docker compose up --build
```

In a second terminal, create the database tables:

```bash
docker compose exec web python manage.py migrate
```

The API is now at http://localhost:8000/api/.

If the `web` container stops on the first run because PostgreSQL is still starting, run `docker compose up` again.

To use the admin panel at http://localhost:8000/admin/, create a user first:

```bash
docker compose exec web python manage.py createsuperuser
```

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET, POST | `/api/categories/` | List or create categories |
| GET, PUT, PATCH, DELETE | `/api/categories/<id>/` | Read, update or delete a category |
| GET, POST | `/api/transactions/` | List or create transactions |
| GET, PUT, PATCH, DELETE | `/api/transactions/<id>/` | Read, update or delete a transaction |
| GET | `/api/analytics/summary/` | Totals, averages and net balance |
| GET | `/api/analytics/by-category/` | Totals and counts by category |
| GET | `/api/analytics/monthly/` | Totals by month for one year |

A category that still has transactions is protected and can't be deleted.

### Analytics parameters

| Endpoint | Parameters |
|---|---|
| `summary` | `from` and `to`, both optional (`YYYY-MM-DD`) |
| `by-category` | `type` is required (`income` or `expense`); `order` is optional (`asc` or `desc`, default `desc`) |
| `monthly` | `year` and `type` are both required |

A missing or invalid `type`, `year` or `order` returns a 400 error with a message.

### Example

Create a category, then add a transaction to it. Use the `id` returned by the first request as `category`.

```bash
curl -X POST http://localhost:8000/api/categories/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Food"}'

curl -X POST http://localhost:8000/api/transactions/ \
  -H "Content-Type: application/json" \
  -d '{"category": 1, "type": "expense", "amount": "12.50", "date": "2026-01-15", "description": "Groceries"}'

curl "http://localhost:8000/api/analytics/monthly/?year=2026&type=expense"
```

```json
{
  "year": 2026,
  "type": "expense",
  "results": [{ "month": "2026-01", "total": "12.50" }]
}
```

## Export to CSV

```bash
docker compose exec web python manage.py export_transactions_csv --out transactions.csv
```

This writes every transaction to `transactions.csv` and the monthly totals to `transactions_monthly_summary.csv`.

## Tests

```bash
docker compose exec web python manage.py test expenses/tests
```

## Project structure

```
config/                 Django settings and URLs
expenses/               Models, serializers, views and URLs
expenses/management/    CSV export command
expenses/tests/         Analytics tests
docker-compose.yml      Django and PostgreSQL containers
```

## Limitations

This is a learning project meant to run locally. It has no user accounts or API authentication, and it uses development settings and a default database password.

## Credits

The Docker and PostgreSQL setup started from [Django_Docker_with_PostgreSql](https://github.com/hadiMh/Django_Docker_with_PostgreSql) by hadiMh.
