# Feedback API

A small FastAPI + SQLAlchemy service for managing products, categories, tags,
users, feedback, and product reviews — built as a set of REST endpoints backed
by a SQLite database.

## Tech stack

- **FastAPI** — web framework / routing
- **SQLAlchemy** — ORM
- **Pydantic** — request/response validation
- **SQLite** — database (file: `users.db`, created automatically on first run)
- **Uvicorn** — ASGI server

## Project structure

```
app/
├── main.py                  # App instance, includes all routers, creates DB tables on startup
├── database.py               # engine, SessionLocal, Base, get_db() dependency
├── models.py                  # SQLAlchemy ORM models
├── schemas.py                  # Pydantic request/response models
└── routers/
    ├── feedback.py             # /feedback
    ├── category.py              # /categories
    ├── tag.py                    # /tags
    ├── user.py                    # /users
    ├── product.py                  # /products
    └── product_feedback.py          # /product-feedback
```

Each router owns one resource. `main.py` is only responsible for creating the
`FastAPI` app, registering routers, and creating tables — it contains no
business logic itself.

## Setup

1. **Clone / place the project** so that the `app/` folder sits at the root of
   your working directory.

2. **Create a virtual environment** (optional but recommended):

   ```bash
   python -m venv venv
   source venv/bin/activate      # macOS/Linux
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies:**

   ```bash
   pip install fastapi uvicorn sqlalchemy pydantic
   ```

4. **Run the server:**

   ```bash
   python -m uvicorn app.main:app --reload
   ```

   The `users.db` SQLite file and all tables are created automatically the
   first time the app starts.

5. **Open the interactive docs:**

   - Swagger UI: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc

> If you're upgrading from an older single-file `main.py` where `users.db`
> already exists without the newer tables/columns (`product_feedback`,
> `is_archived`), delete `users.db` and let it regenerate — this project
> doesn't use migrations, so schema changes only apply to fresh databases.

## Data model

```
Category            Tag                User
├─ id               ├─ id              ├─ id
└─ name              └─ name            ├─ name
                                          └─ email (unique)

Feedback             Product                        ProductFeedback
├─ id                ├─ product_id (PK)              ├─ id
├─ name              ├─ product_name                  ├─ comment
└─ comment           ├─ quantity                        ├─ rating
                      ├─ in_stock                         ├─ product_id (FK → product.product_id)
                      ├─ is_archived                       
                      └─ items (→ ProductFeedback)
```

`Product` and `ProductFeedback` have a one-to-many relationship: a product can
have many feedback/review entries, and each review belongs to exactly one
product (`ondelete="CASCADE"` — deleting a product removes its feedback).

## API Reference

### Root

| Method | Path | Description |
|---|---|---|
| GET | `/` | Health check — returns `{"message": "Home page"}` |

### Feedback

| Method | Path | Description |
|---|---|---|
| POST | `/feedback` | Create feedback. `400` if a feedback entry with the same `name` already exists. |
| GET | `/feedback` | List feedback. Optional `?name=` query param filters by exact name; omit it to get everything. |

**Create request body:**
```json
{ "name": "Alice", "comment": "Great service!" }
```

### Categories

| Method | Path | Description |
|---|---|---|
| GET | `/categories` | List all categories. |
| POST | `/categories` | Create a category. `409` if the name already exists. |

**Create request body:**
```json
{ "name": "Electronics" }
```

### Tags

| Method | Path | Description |
|---|---|---|
| POST | `/tags` | Create a tag. `409` if the name already exists. |

**Create request body:**
```json
{ "name": "Bestseller" }
```

### Users

| Method | Path | Description |
|---|---|---|
| POST | `/users/` | Create a user. `400` if the email already exists. |
| GET | `/users/` | List all users. |

**Create request body:**
```json
{ "name": "Bob", "email": "bob@example.com" }
```

### Products

| Method | Path | Description |
|---|---|---|
| POST | `/products` | Create a product. `409` if a product with the same `product_name` already exists. |
| GET | `/products` | List all products. |
| GET | `/products/search?name=` | Case-insensitive partial match on `product_name`. `404` if nothing matches. |
| POST | `/products/{product_id}/archive` | Marks a product as archived (`is_archived = true`). `404` if the product doesn't exist. |

**Create request body:**
```json
{
  "product_name": "USB-C Cable",
  "quantity": 25,
  "in_stock": true,
  "is_archived": false
}
```

### Product Feedback

| Method | Path | Description |
|---|---|---|
| POST | `/product-feedback` | Leave a review for a product. `404` if the product doesn't exist; `400` if the product is archived (archived products can't be reviewed). |

**Create request body:**
```json
{
  "comment": "Works great, fast shipping.",
  "rating": 5,
  "product_id": 1
}
```
`rating` must be an integer between `1` and `5`.

## Error responses

All errors return FastAPI's standard shape:

```json
{ "detail": "Product not found" }
```

| Status | Meaning |
|---|---|
| 400 | Bad request — duplicate feedback/user, or reviewing an archived product |
| 404 | Resource not found |
| 409 | Conflict — duplicate category, tag, or product |
| 422 | Validation error (e.g. missing field, wrong type, `rating` out of range, negative `quantity`) — returned automatically by FastAPI/Pydantic |

## Notes

- There are no update/delete endpoints for `User` in this version (they're
  stubbed out as comments in the original file); only create and list are
  wired up.
- `product_id` is *not* part of `ProductCreate` — it's auto-assigned by the
  database as the primary key.
- No authentication is implemented; all endpoints are open.