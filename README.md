# Fixdesk V2

**CS102 final · Option 1 (instructor approval to confirm).** Students report accommodation faults and track progress; staff handle requests only for their own residence.

## Current stack and scope

Per the user's revised infrastructure requirements: **Next.js** (`frontend/`), **FastAPI** (`backend/`), **Replit PostgreSQL**, **Replit Auth**, **Replit Publish**. No Supabase, Neon account, Vercel, Render, paid analytics provider, or runtime AI is required. Replit resource usage remains subject to the user's account allowances; this is not a promise of zero hosting cost.

The chosen forest-green midterm design and student → submit → confirmation → history journey are reused. Student search/status/category filters and staff queue, one-step status updates, residence analytics, new-request category priorities and open-request CSV use the actual API. Server-side event records go directly into PostgreSQL.

## Links and honest release status

- Live app: **PENDING user publishing**. The preview URL is not a submitted production URL.
- API docs: **`/docs`** (redirects to `/api/docs`) on the published host; public in preview now.
- Demo video: **PENDING user recording**.
- Five real mapped demo identities and multi-account/physical-phone walkthrough: **PENDING**.
- GitHub PRs: **PENDING**. The connected GitHub account returned 404 for the requested repository; no pushes or PRs are claimed. See [Git workflow](docs/git-workflow.md).
- Peer review, instructor invitation, deadline/Option 1 confirmation and final tag: **PENDING**.

## Fresh clone: Replit (recommended)

1. Import the repository into Replit with Node.js 24, Python 3.13 and built-in PostgreSQL. Replit supplies `DATABASE_URL` and `REPL_ID`; do not paste credentials into code. This project already has its database and runtimes configured.
2. Install: `pnpm install --frozen-lockfile && uv sync --frozen`.
3. On a **fresh development database only**, apply the initial schema and seed:
   ```sh
   uv run --frozen python -m backend.manage initial --development
   uv run --frozen python -m backend.manage snapshot --development
   git add docs/schema.md docs/migration-evidence.json
   git commit -m "Record populated database before priority migration"
   uv run --frozen python -m backend.manage priority --development
   uv run --frozen python -m backend.manage auth --development
   ```
   The initial step is idempotent; the migration tool refuses a manufactured “before” snapshot after priority has been applied. Do not repeat the priority step after users have changed data. No development migration command runs in a production build or startup.
4. Run the configured frontend and API workflows. The web service starts Next.js; the API service starts FastAPI, not the preserved Vite/Express code.
5. Log in and privately map verified demo identities as described below. No provider keys are required.

## Provisioning and identity verification

Authentication verifies Replit OIDC tokens on FastAPI, including signature, issuer, audience, expiry and nonce; PKCE/state bind the authorization code flow. Opaque, hashed, HTTP-only session tokens live in PostgreSQL. Sessions expire no later than the verified identity token and last at most eight hours. Writes require a CSRF token. No passwords, JWTs or role/residence choices enter the frontend.

Only existing provisioned local accounts can be mapped. An unmapped verified sign-in returns **403**, records its subject privately in `pending_identities`, and does not create an authorized session. In the **development database pane**, privately inspect pending subjects:

```sql
SELECT auth_subject, last_seen FROM pending_identities ORDER BY last_seen DESC;
```

After verifying which person owns that sign-in, use the development-only tool:

```sh
uv run --frozen python -m backend.manage map-user --development \
  --user-id 1001 --subject 'VERIFIED_SUBJECT_FROM_PRIVATE_DATABASE'
```

Provision five distinct demo accounts: Student A1=`1001`, Student A2=`1002`, Student B1=`2001`, Staff A=`1000`, Staff B=`2000`. Subjects are opaque strings, not Supabase UUIDs. Never commit actual subjects, cookies, tokens or credentials. Sign in again after mapping. Do not grant residence staff an administrative provisioning endpoint.

For an already published database, mappings are **data**, not schema: later development mappings do not automatically update production. An operator must inspect verified pending identities and map the appropriate existing user in the production database pane. No automatic production data mutation or migration script is provided.

## Run and test

```sh
pnpm test                                  # PostgreSQL API + preserved seed tests
pnpm run typecheck                        # all TypeScript packages, including Next.js
pnpm --filter @workspace/frontend build   # production Next.js build
python scripts/export-openapi.py          # export FastAPI contract and regenerate clients
```

Use `uv run --frozen python ...` in a clone where Python dependencies are not already on PATH. Tests create an isolated PostgreSQL schema **inside a rollback transaction for every test**, never change public application fixtures, and refuse a Replit production run. Signed-token tests use generated RSA keys; this is cryptographic verification, not evidence of a completed real-account OAuth walkthrough.

In a conventional local shell:

```sh
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8080 --no-access-log
# Separate shell, with local-only API_INTERNAL_URL=http://localhost:8080:
pnpm --filter @workspace/frontend dev
```

Set a local PostgreSQL `DATABASE_URL` privately. A real OAuth walkthrough needs the registered Replit application's reachable callback URL. Do not replace it with a local fake-login endpoint.

### Docker

Both Dockerfiles and `compose.yaml` are included. Docker is for portability/local verification; Replit publishing uses its native processes, not containers.

```sh
# Create an ignored local .env with a random hex POSTGRES_PASSWORD.
# Include REPL_ID only for the registered Replit client; never copy user passwords.
docker compose build
docker compose up -d --wait
docker compose exec backend python -m backend.manage initial --development
docker compose exec backend python -m backend.manage snapshot --development
# Review/retain the BEFORE evidence before the next step.
docker compose exec backend python -m backend.manage priority --development
docker compose exec backend python -m backend.manage auth --development
docker compose exec backend python -m pytest tests -q
```

Open `http://localhost:3000/login`; the Next.js server proxies `/api` internally to FastAPI. Local Docker does not bypass real identity verification. Local data persists in the named volume. `docker compose down` keeps data; **`docker compose down --volumes` deletes that local database**.

`python scripts/verify-docker.py` builds and runs a uniquely named disposable stack with an internally generated temporary credential, tests the PostgreSQL migrations/API and production Next.js HTTP server, then deletes **only that disposable stack and its volume**. It never receives Replit database credentials. See [actual test evidence](docs/test-results.md) for the observed result.

## Publishing

See [Replit publishing instructions](docs/publishing.md). Both active artifact services have production commands configured. The user must review the database schema diff and publishing estimate and click Publish. No schema writes occur in a build/start command. Verify live `/docs`, real sign-in, five-account isolation and mobile flows before treating the assignment as released.

## Reuse, AI tools and limitations

- Reused **my own** midterm prototype in `artifacts/fixdesk/`, its palette/journey, deterministic `backend/seed.py`, `seed.sql`, portable `schema.sql`, and the eight original seed tests.
- Midterm docs are retained in `docs/midterm/`; the supplied final kit is retained in `docs/final-kit/`, with original uploads still present.
- Replit Agent assisted with implementation, tests, migration verification, configuration and documentation. Its frontend design helper ported the existing UI into Next.js. No runtime AI is used.
- Actual verification and known gaps: [test results](docs/test-results.md), [build log](docs/build-log.md), [rubric audit](docs/rubric-audit.md).
- Never create or push `final-submission` until the user has reviewed the live app, recorded the demo and completed this README.
