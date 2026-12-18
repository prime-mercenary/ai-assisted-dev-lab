# Backend Guidelines (Python Flask)

These rules apply to everything in `backend/`. Your AI tool must follow them too (referenced from `AGENTS.md`).

## 1. Tech Stack

| Item | Choice |
|---|---|
| Language | Python 3.11+ |
| Framework | Flask 3 (application factory + blueprints) |
| ORM / DB | Flask-SQLAlchemy + **SQLite** (`backend/instance/sms.db`) |
| Auth | Flask-JWT-Extended (access token only) |
| Validation | `marshmallow` schemas |
| CORS | Flask-CORS (restricted origin) |
| Config | `python-dotenv` (`.env`) |
| Tests | `pytest` (+ Flask test client) |
| Style | PEP 8, `black` (optional), `flake8` (optional) |

Install: `pip install flask flask-sqlalchemy flask-jwt-extended flask-cors marshmallow python-dotenv pytest`, then `pip freeze > requirements.txt`. (This is the Python dependency file. It is unrelated to `docs/requirements.md`.)

## 2. Folder Structure

```
backend/
├── run.py                      # entry point: app = create_app(); app.run()
├── requirements.txt
├── .env.example                # SECRET_KEY, JWT_SECRET_KEY, DATABASE_URL, CORS_ORIGIN
├── seed.py                     # resets DB and loads demo data
├── app/
│   ├── __init__.py             # create_app(config) factory, registers blueprints
│   ├── config.py               # Config, TestConfig
│   ├── extensions.py           # db = SQLAlchemy(), jwt = JWTManager(), cors
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── department.py
│   │   ├── student.py
│   │   ├── course.py
│   │   ├── enrollment.py
│   │   ├── attendance.py
│   │   └── mark.py
│   ├── schemas/                # marshmallow: validation + serialization
│   │   ├── auth_schema.py
│   │   ├── student_schema.py
│   │   ├── course_schema.py
│   │   ├── attendance_schema.py
│   │   └── mark_schema.py
│   ├── services/               # business logic, no Flask request objects here
│   │   ├── auth_service.py
│   │   ├── student_service.py
│   │   ├── course_service.py
│   │   ├── enrollment_service.py
│   │   ├── attendance_service.py
│   │   ├── mark_service.py
│   │   └── dashboard_service.py
│   ├── routes/                 # blueprints, thin controllers
│   │   ├── auth_routes.py
│   │   ├── student_routes.py
│   │   ├── course_routes.py
│   │   ├── enrollment_routes.py
│   │   ├── attendance_routes.py
│   │   ├── mark_routes.py
│   │   ├── me_routes.py
│   │   └── dashboard_routes.py
│   └── utils/
│       ├── errors.py           # AppError classes + error handlers
│       ├── responses.py        # success(), paginated()
│       ├── security.py         # role_required decorator, password policy
│       └── pagination.py
└── tests/
    ├── conftest.py             # app, client, admin_token, student_token fixtures
    ├── test_auth.py
    ├── test_students.py
    ├── test_courses.py
    ├── test_enrollments.py
    ├── test_attendance.py
    ├── test_marks.py
    └── test_authorization.py
```

## 3. Layered Architecture (the most important rule)

```
HTTP request
   │
   ▼
routes/      parse request, call schema to validate, call a service, return response
   │
   ▼
services/    business rules (uniqueness, active checks, calculations), DB queries
   │
   ▼
models/      table definitions only (columns, relationships, tiny helpers)
```

| Layer | Allowed | Not allowed |
|---|---|---|
| **Route** | Read `request.json` / query args, validate with a schema, call one service function, return `success(...)` | Business rules, DB queries, loops over data |
| **Service** | Queries, rules, calculations, raising `AppError` | Importing `request`, building HTTP responses |
| **Model** | Columns, relationships, `__repr__`, simple properties | Business rules, `request`, commits |

A route function should be about 10 lines. If it is longer, logic belongs in a service.

## 4. Application Factory and Config

```python
# app/__init__.py
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, origins=[app.config["CORS_ORIGIN"]])
    register_blueprints(app)
    register_error_handlers(app)
    with app.app_context():
        db.create_all()
    return app
```

- Configuration comes from environment variables loaded from `.env`. **Never hard-code secrets.**
- `.env` is git-ignored. Commit `.env.example` with fake values.
- `TestConfig` uses `sqlite:///:memory:` so tests never touch real data.
- `JWT_ACCESS_TOKEN_EXPIRES` = 60 minutes.
- Migrations: `db.create_all()` + `seed.py` is enough for this lab. (Stretch: Flask-Migrate.)

## 5. API Conventions

Full endpoint list: [api-spec.md](api-spec.md).

- Base path `/api/v1`. Resource names are plural nouns: `/students`, `/courses`.
- HTTP verbs: `GET` read, `POST` create, `PUT` update, `DELETE` remove/deactivate.
- JSON keys are `snake_case`. Dates `YYYY-MM-DD`. Timestamps UTC ISO 8601.
- **Success envelope:** `{ "data": ..., "meta": {...} }` (`meta` only for paginated lists).
- **Error envelope:** `{ "error": { "code": "VALIDATION_ERROR", "message": "...", "details": { "field": "message" } } }`

| Situation | Status | `error.code` |
|---|---|---|
| Created | 201 | n/a |
| OK | 200 | n/a |
| Malformed JSON / bad query param | 400 | `BAD_REQUEST` |
| Missing / invalid / expired token, bad login | 401 | `UNAUTHENTICATED` |
| Wrong role, or accessing another student's data | 403 | `FORBIDDEN` |
| Record not found | 404 | `NOT_FOUND` |
| Duplicate or blocked by existing data | 409 | `CONFLICT` |
| Field validation failed / business rule on input | 422 | `VALIDATION_ERROR` |
| Unexpected exception | 500 | `SERVER_ERROR` (generic message only) |

- Pagination query params: `page` (default 1), `per_page` (default 10, max 50). Response `meta`: `{ "page", "per_page", "total", "pages" }`.
- Use one helper `paginate(query, page, per_page)` in `utils/pagination.py`.

## 6. Validation (marshmallow)

- Every request body is validated by a schema **before** the service runs.
- Schemas encode the rules in [requirements.md](requirements.md) section 7 (use `validate.Length`, `validate.Range`, `validate.Regexp`, `validate.OneOf`).
- Use `unknown = EXCLUDE` or `RAISE` deliberately. Never let clients set fields like `id`, `role`, `is_active`, `created_at` through a create/update body (prevents mass assignment).
- On `ValidationError`, the global handler converts `err.messages` into the `details` object (`422`).
- Query parameters (`page`, `semester`, `department_id`) are validated and converted too. A bad value returns `400`, not a crash.

## 7. Authentication and Authorization

- Login: find user by email (lower-cased), `check_password_hash`, require `is_active`. Return the same `401` message for unknown email, wrong password and inactive user.
- Token identity: `create_access_token(identity=str(user.id), additional_claims={"role": user.role})`.
- Protect routes with `@jwt_required()` and, for role limits, a custom decorator:

```python
@student_bp.get("")
@role_required("admin")
def list_students():
    ...
```

- **Student self-access:** `/me/*` routes read the user id from the token and never accept an id from the client. `/students/<id>` and the other admin routes are admin-only, so a student calling them (even for their own id) gets `403` from `role_required`.
- Hash with `werkzeug.security.generate_password_hash`. Never store, return or log plain passwords (exception: the one-time `temp_password` in the create-student response).
- Temp password: generate with `secrets.token_urlsafe(8)` plus a digit and letter guarantee so it passes the password policy.
- Never return `password_hash`. Serialization schemas must exclude it.

## 8. Database and Models

Tables and constraints: [database-schema.md](database-schema.md).

- Models inherit `db.Model`; table names are plural `snake_case`.
- Enforce rules **in the database too**: `unique=True`, `nullable=False`, `ForeignKey`, `UniqueConstraint("student_id", "course_id")`, `CheckConstraint`.
- Use the ORM for every query. Never build SQL with f-strings or `+`.
- Use `db.session.commit()` in services (once per operation). On exception, `db.session.rollback()`.
- Avoid N+1 queries: use `joinedload`/`selectinload` when serializing relationships in lists.
- Search: `or_(Student.first_name.ilike(f"%{q}%"), ...)`. The pattern is a bound parameter, so this is safe.
- `created_at` / `updated_at`: use `datetime.now(timezone.utc)`.

## 9. Error Handling

```python
# utils/errors.py
class AppError(Exception):
    status_code = 500
    code = "SERVER_ERROR"
    def __init__(self, message, details=None): ...

class NotFoundError(AppError):   status_code = 404; code = "NOT_FOUND"
class ConflictError(AppError):   status_code = 409; code = "CONFLICT"
class ForbiddenError(AppError):  status_code = 403; code = "FORBIDDEN"
class ValidationFailed(AppError): status_code = 422; code = "VALIDATION_ERROR"
```

- Services **raise** these. One global `@app.errorhandler(AppError)` turns them into the error envelope.
- Also handle `marshmallow.ValidationError`, JWT errors (401), `404`/`405` HTML defaults (return JSON), and a catch-all `Exception` (log with `app.logger.exception`, return generic 500).
- Never return `str(exception)` or a traceback to the client.

## 10. Business Logic Checklist (must live in services, not routes)

- Create student: check email + roll uniqueness, create `User` and `Student` in one transaction, return the temp password once.
- Update student: roll number is ignored/rejected; email change updates `User.email`.
- Deactivate student: set `status="inactive"` and `user.is_active=False` together.
- Enroll: student exists and is active, course exists, not already enrolled.
- Unenroll: delete enrollment and its attendance and marks (cascade).
- Delete course: reject with `409` if any enrollment exists.
- Attendance save: date not in the future; every `student_id` must be actively enrolled in that course; upsert per (enrollment, date) inside one transaction.
- Marks save: assessment type in the allowed list; `0 <= obtained <= max`; upsert per (enrollment, assessment).
- Attendance summary and grade calculation: pure functions, unit-tested, no division by zero.

## 11. Logging

- Use `app.logger` (not `print`). Log startup, auth failures (without the password), and every unexpected exception with a stack trace.
- Never log passwords, tokens or full request bodies.

## 12. Security Checklist

- [ ] Secrets only from environment variables
- [ ] Passwords hashed, never returned
- [ ] Every non-login route requires a valid JWT
- [ ] Role checks on every admin route; ownership checks on student data
- [ ] ORM only, no string-built SQL
- [ ] CORS limited to the frontend origin (not `*`)
- [ ] Mass assignment prevented (explicit schema fields)
- [ ] `debug=True` only in development, never as the default
- [ ] Error responses leak no internals

## 13. Testing Guidelines

- `pytest` with fixtures in `tests/conftest.py`: `app` (TestConfig), `client`, `admin_token`, `student_token`, helper `make_student()`.
- Each test is independent (fresh in-memory DB per test or per function).
- Naming: `test_<what>_<condition>_<expected>`, for example `test_create_student_duplicate_roll_returns_409`.
- Minimum coverage (about 15+ tests):
  1. Login success, wrong password, inactive user
  2. Protected route without token returns 401
  3. Student calling an admin route returns 403
  4. Student reading another student's record returns 403
  5. Create student valid, duplicate email, duplicate roll, invalid fields
  6. Student list pagination + search
  7. Deactivate blocks login
  8. Course create duplicate code
  9. Delete course with enrollments returns 409
  10. Duplicate enrollment returns 409
  11. Enroll inactive student returns 422
  12. Attendance upsert, no duplicate rows, future date rejected
  13. Marks out of range rejected
  14. Grade and percentage calculation, including the no-marks case
- Run: `pytest -q`. All tests must pass before every push.

## 14. Code Style

- PEP 8, 4 spaces, lines up to 100 characters.
- `snake_case` functions/variables, `PascalCase` classes, `UPPER_SNAKE` constants.
- Type hints on service functions are encouraged.
- A short docstring on every service function saying what it does and which errors it raises.
- No commented-out code, no unused imports, no `print`.
- Imports ordered: standard library, third party, local.

## 15. Git and Commit Rules

- Small commits: `feat(api): add student search (FR-STU-03)`.
- Never commit `.env`, `instance/*.db`, `__pycache__/`, `.venv/`.
- Run `pytest -q` before committing.

## 16. Definition of Done: a Backend Feature

- [ ] Endpoint matches `api-spec.md` (path, verb, request, response, status codes)
- [ ] Request validated by a schema; messages match `requirements.md` section 7
- [ ] Rules enforced in the service **and** by DB constraints where possible
- [ ] Auth + role/ownership check in place
- [ ] Tests: success path, validation failure, auth failure, and one edge case
- [ ] Tried with a REST client (Thunder Client / curl / Postman) before connecting the UI
- [ ] No stack traces or sensitive fields in any response
- [ ] You can explain every line without the AI open
