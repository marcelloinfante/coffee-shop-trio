# Coffee Shop Trio API

A backend API for a coffee shop ordering flow, built as an interview exercise with production-leaning choices: clear domain boundaries, async I/O, containerized development, documented endpoints, and a fully covered test suite.

This project handles:

- customer registration and authentication
- JWT and Google OAuth login flows
- menu browsing with product variations
- order creation with payment validation
- order status progression for managers
- admin access for operational visibility

The codebase is intentionally compact, but it does not feel like a toy project. The structure favors maintainability, testability, and predictable developer onboarding.

## Live deployment

There is also a deployed version of this API available for review:

- Base URL: `https://api.trio-coffee-shop.com`
- Swagger UI: `https://api.trio-coffee-shop.com/api/v1/docs`
- ReDoc: `https://api.trio-coffee-shop.com/api/v1/redoc`
- OpenAPI JSON: `https://api.trio-coffee-shop.com/api/v1/openapi.json`
- Healthcheck: `https://api.trio-coffee-shop.com/healthcheck`
- Admin: `https://api.trio-coffee-shop.com/admin`
  - Manager user: `test@test.com`
  - Manager password: `test123`

The deployed environment already exposes the main application flows, including JWT authentication, Google OAuth login, menu browsing, order creation, order status management, and the SQLAdmin back office.

## Why this project stands out

- Thin FastAPI routes keep HTTP concerns separate from business logic.
- Interactors centralize use cases such as login, order creation, and status updates.
- SQLModel models are shared cleanly across persistence and API contracts.
- Responses are exposed in camelCase while internal Python code remains idiomatic snake_case.
- OpenAPI examples live next to the models and endpoints they document.
- The test suite currently reaches 100% coverage with validated commands.
- Docker Compose gives a reproducible local environment with PostgreSQL and optional Traefik routing.

## Tech stack

- Python 3.13
- FastAPI
- SQLModel and SQLAlchemy asyncio
- PostgreSQL 17
- Alembic
- SQLAdmin
- httpx
- Pydantic Settings
- JWT auth with python-jose
- Google OAuth integration
- Docker and Docker Compose
- Multi-stage Docker build
- Traefik for local HTTPS routing
- pytest, pytest-asyncio, pytest-mock, coverage, pytest-cov
- uv for dependency management and environment sync

## Architecture

This is a modular monolith organized by responsibility rather than by framework artifacts alone.

### High-level layers

- `app/main.py`: application bootstrap, lifespan management, CORS, admin registration, v1 mounting
- `app/api/v1/`: HTTP layer, request/response contracts, route wiring
- `app/dependencies/`: reusable FastAPI dependencies such as DB sessions and authenticated users
- `app/interactors/`: application use cases and business rules
- `app/models/`: SQLModel entities plus input/output schemas
- `app/utils/`: focused helper functions such as token encoding/decoding and password hashing
- `app/admin/`: SQLAdmin views and admin authentication
- `app/migrations/`: Alembic migration setup and versions

### Request flow

1. A route in `app/api/v1` receives the request.
2. FastAPI resolves dependencies such as the async DB session and current user.
3. The route delegates business behavior to an interactor.
4. The interactor queries or persists models and may call external services.
5. The route returns a typed response model documented in OpenAPI.

### Domain model

The core entities are straightforward and well suited to the problem:

- `User`: customer or manager account
- `Product`: menu item with a base price
- `Variation`: modifier such as flavor, size, or topping
- `ProductVariationLink`: allowed product/variation combinations
- `Order`: customer order with lifecycle status
- `OrderItem`: line item tying a product and variation to an order

### Design decisions

#### Thin controllers, explicit use cases

Routes stay small and mostly validate input, declare OpenAPI metadata, and call interactors. That keeps business rules out of decorators and request handlers.

#### Async by default

The API uses async database access and async HTTP calls. That is a good fit for an IO-heavy service that talks to PostgreSQL and an external payment endpoint.

#### API ergonomics without sacrificing Python conventions

`BaseSQLModel` configures camelCase aliases for API responses while preserving snake_case in Python. The result is a frontend-friendly API without awkward internal naming.

#### OpenAPI documentation close to the code

Examples and response payloads are defined near the relevant models and endpoints. This keeps the docs honest and reduces drift.

#### Docker-first developer experience

The default workflow is intentionally containerized. A new reviewer can build, migrate, run, and test the project with a short set of commands and no dependency guesswork. The Docker image itself uses a multi-stage build, which keeps the runtime image cleaner and closer to deployment-oriented expectations.

## Main features

### Authentication

- email/password registration
- email/password login
- OAuth2-compatible token endpoint
- Google OAuth login flow
- role-aware authorization for manager-only actions

### Menu and ordering

- list products with supported variations
- validate product/variation combinations before ordering
- calculate total order price on the server
- submit payment through the external challenge payment API
- persist orders and order items after successful payment

### Order lifecycle

- customers can create and view their own orders
- managers can advance order status transitions

### Operations

- `/healthcheck` endpoint
- SQLAdmin back office
- Alembic migrations
- seed script for demo data

## Project structure

```text
.
├── app/
│   ├── admin/
│   ├── api/
│   │   └── v1/
│   ├── dependencies/
│   ├── interactors/
│   ├── migrations/
│   ├── models/
│   ├── utils/
│   ├── config.py
│   ├── db.py
│   ├── main.py
│   └── seeds.py
├── tests/
├── compose.yml
├── Dockerfile
├── pyproject.toml
└── README.md
```

## Running the project

### Prerequisites

- Docker
- Docker Compose

That is the recommended path for reviewing this project. It is the fastest way to get a consistent environment.

### Environment configuration

For an interview/demo run, the project has development defaults and can start without a custom `.env` file.

For a cleaner local setup, you can define a `.env` file with overrides such as:

```env
SECRET_KEY=change-me
ADMIN_SECRET_KEY=change-me-too
DATABASE_URL=postgresql+asyncpg://coffeeshop:coffeeshop@db:5432/coffeeshop
ALLOW_ORIGINS=["*"]
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URL=http://localhost:8000/api/v1/auth/google
```

Notes:

- Google OAuth is optional for local evaluation.
- Default settings are development-oriented; secrets should always be overridden outside a throwaway environment.

### Docker quick start

1. Build the containers:

```bash
docker compose up --build -d
```

2. Apply database migrations:

```bash
docker compose run api alembic upgrade head
```

3. Optionally seed the database with demo data:

```bash
docker compose run api python app/seeds.py
```

4. Start the application stack:

```bash
docker compose up --watch
```

This is the recommended development mode. With `--watch`, changes to the application code are synced automatically, and changes to dependency files such as the package lock trigger a rebuild so the server is updated without manual restart steps.

5. Stop everything when finished:

```bash
docker compose down
```

### Available local services

- API: http://localhost:8000
- Admin: http://localhost:8000/admin
- Swagger UI: http://localhost:8000/api/v1/docs
- ReDoc: http://localhost:8000/api/v1/redoc

The Compose stack also includes Traefik for local HTTPS routing. If you want to use it, the service labels are already configured for host-based routes such as `api.coffeeshop.localhost`.

### Admin area

SQLAdmin is mounted on the main app and is useful for quick inspection of users, orders, products, variations, and join records. Only for Manager Users.

If you run the seed script, it creates a manager user:

- email: `test@test.com`
- password: `test123`

## Database workflow

### Create a migration

```bash
docker compose run api alembic revision --autogenerate -m "describe_change"
```

### Apply migrations

```bash
docker compose run api alembic upgrade head
```

### Roll back all migrations

```bash
docker compose run api alembic downgrade base
```

### Show migration history

```bash
docker compose run api alembic history
```

### Reset the database volume

```bash
docker compose down -v
```

## Testing

The test suite is one of the strongest parts of the project. It covers API routes, interactors, dependencies, admin authentication, utilities, and application bootstrap behavior.

### Run the full test suite

Validated command:

```bash
docker compose run --build api pytest
```

At the time of writing, this command passes cleanly with the full suite.

### Run coverage

Validated commands:

```bash
docker compose run --build api coverage run -m pytest
docker compose run api coverage report
```

### Generate the HTML coverage report

```bash
docker compose run --build api coverage run -m pytest
docker compose run api coverage html
```

The HTML report is written to `htmlcov/`.

## API overview

### Authentication routes

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/token`
- `GET /api/v1/auth/google/login`
- `GET /api/v1/auth/google`

### User routes

- `GET /api/v1/user`
- `PUT /api/v1/user`
- `DELETE /api/v1/user`

### Menu routes

- `GET /api/v1/menu`

### Order routes

- `POST /api/v1/orders`
- `GET /api/v1/orders/{order_id}`
- `PATCH /api/v1/orders/{order_id}/status`

## External integrations

### Payment API

Order creation calls the Trio challenge payment endpoint:

- `https://challenge.trio.dev/api/v1/payment`

The order is persisted only after a successful payment response. Failures are translated into appropriate HTTP errors, which keeps the contract explicit for clients.

### Google OAuth

Google OAuth is supported as an alternative login path. For local review, it is optional and only needs to be configured if you want to exercise that flow manually.

## Technical notes

### Serialization

The API returns camelCase fields, for example `basePrice`, `totalPrice`, and `createdAt`, even though the Python code remains snake_case internally.

### Session handling

The application uses an async SQLAlchemy engine and provides sessions through FastAPI dependencies. This keeps transaction handling centralized and route code small.

### Lifespan resources

An async `httpx` client is created once in the app lifespan and reused by the mounted v1 app for outbound requests.

### Documentation quality

Response examples and request examples are embedded into models and routes, which makes the generated docs unusually useful for a project of this size.

## Interview framing

As an interview submission, this project tries to do the important things well:

- it is easy to boot locally
- the code is organized around use cases instead of framework sprawl
- the API surface is documented and typed
- the tests are not decorative; they validate the behavior end to end

That balance matters more here than adding unnecessary complexity. The implementation shows care in structure and engineering discipline without turning a small domain into a large architecture exercise.

## Next things I would improve in a production follow-up

- tighten default security settings for non-local environments
- add rate limiting to auth-sensitive endpoints
- add OAuth state and nonce validation for stronger Google login hardening
- introduce CI automation for migrations, tests, and coverage gates
- add structured environment examples via a committed `.env.example`

## License

This repository was prepared as a technical/interview exercise.
