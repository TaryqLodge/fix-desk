# Actual verification results

## Replit development PostgreSQL — 2026-12-06

- `python -m backend.manage initial --development` executed twice: both returned 2 residences, 120 rooms, 122 users, 4 categories, 100 requests and 198 history rows.
- `python -m unittest discover -s tests -v`: **8 passed**, original seed tests unchanged. These original tests use SQLite solely for deterministic fixture validation, not as the runtime database.
- `python -m backend.manage snapshot --development`: recorded real 100-row count and original-column SHA256 into `docs/schema.md` **before** migration 002; expectation committed before executing DDL.
- `python -m backend.manage priority --development`: **100 before/after; identical original-column hash; 100 normal priorities, 0 nulls**. No drop or reseed between snapshot and alteration. See `migration-evidence.json`.
- `python -m backend.manage auth --development`: identity/session/event tables applied.
- `pnpm test`: **37 passed** (8 original seed tests + 29 PostgreSQL/API/identity/migration cases), 1 upstream Starlette/httpx deprecation warning, 8.05 seconds in the observed run.
- `pnpm run typecheck`: passed for all five checked workspace packages, including Next.js, after integration fixes.
- The frontend implementation's `pnpm --filter @workspace/frontend run build`: passed.
- Through the actual shared proxy: `/api/health` **200** with connected database; `/api/me` **401** without a session.
- Real provider discovery at `https://replit.com/oidc/.well-known/openid-configuration` succeeded. Advertised signing algorithms RS256/PS256 are supported by FastAPI verification. This is provider connectivity, **not** proof of a completed human login.
- Actual `/api/login` returned **302** to replit.com with **S256 PKCE**, state and nonce, and `/api/callback` redirect path. No tokens were logged.
- Mobile-sized screenshot at **375×812** showed the public login page rendering correctly. No signed-in UI screenshot is claimed.

## Automated coverage

Missing/invalid/expired session; real RSA signature, issuer, audience, expiry and nonce validation; own access; same-residence student isolation; cross-residence student/staff list/detail/update; create with server-owned fields and initialized history; eleven invalid input cases; student forbidden actions; exact next-stage transitions; skip/reverse/repeat/final conflicts; injected failure rolls status/history back together; literal search/status/category filters and late flags; staff-only analytics; residence-isolated future defaults; scoped formula-safe CSV; scoped PostgreSQL events; CSRF; server logout; session revocation on identity remap; public docs/private categories; actual populated DDL preservation in rollback fixtures; signed but unprovisioned identities denied and one-use state consumed.

Tests use actual PostgreSQL schemas and rollback transactions, not a SQLite API substitute. OAuth network responses are mocked only where needed to exercise deterministic signed-token callbacks. The suite never maps or edits the application's public demo users.

## Docker

`python scripts/verify-docker.py` **exited 0** after actual execution:

- Built both backend and production Next.js frontend images.
- Started PostgreSQL 16, FastAPI and Next.js through Docker Compose; all services became healthy.
- Ran initial seed, pre-migration snapshot, actual populated priority migration and auth schema in the disposable PostgreSQL container.
- Observed the same **100 original requests/hash preserved, 100 normal priorities, zero nulls**.
- Ran **37 tests passed**, 1 upstream deprecation warning, **6.14 seconds** inside the backend container.
- Actual container HTTP: Next.js `/login` **200**, FastAPI health **200**, frontend-proxied unauthenticated `/api/me` **401**.
- Removed only the uniquely named verification containers, network and disposable volume. No Replit database credentials or application rows were used.
- Full build/execution output is retained in ignored `generated-artifacts/docker-verification.log`.

The migration tool's snapshot environment label originally defaulted to “Replit development PostgreSQL” inside the Docker run. Compose now explicitly sets the evidence label to “Docker local PostgreSQL”; this reporting-only correction does not change the observed database execution.

## Still pending — not claimed

- Real interactive OIDC callback and five privately provisioned accounts.
- Real-person multi-account isolation through screens/direct URLs/API.
- Signed-in UI screenshot/phone verification (authentication is not bypassed).
- Physical-phone usability target and peer review.
- Production publishing and live `/docs`/database checks.
- GitHub pushes/PRs, video and final tag.
