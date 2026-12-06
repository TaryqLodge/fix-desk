# Fixdesk final assessment audit

Audit date: 2026-12-06. Evidence below is from the current source, Replit development PostgreSQL, the passing automated suite, actual Docker Compose execution and GitHub API. “Passed” means the named check actually ran; it does not imply an instructor or real assessment user accepted it.

## Part 1 — Application and evidence

| Requirement | Result and evidence |
|---|---|
| Next.js + FastAPI in Docker | **Passed.** `frontend/Dockerfile`, `backend/Dockerfile`, `compose.yaml`; `python scripts/verify-docker.py` built and started the real stack. |
| Frontend/backend round trip | **Passed in Docker.** The production Next.js server proxied `/api/health` to FastAPI and PostgreSQL (200, connected). The proxied anonymous `/api/me` returned the expected 401. |
| Deliberately invalid request | **Passed by API tests.** `tests/test_api.py::test_specific_invalid_create_fields` sends malformed/extra/forged create fields; backend rejects them with 422. This is an authenticated API test, not the unauthenticated curl check. |
| Acceptance check | **Browser journey passed with synthetic signed OIDC test identities:** first login, create/read after reload, logout, second-account isolation, and returning-account data retention. This is not a human provider login or instructor acceptance. The new delete action has API tests but has not had a separate interactive human review. |
| Permission log and commit history | `docs/access-matrix.md`, `docs/build-log.md`, `docs/test-results.md`; local staged ticket history is visible via `git log --oneline --all`. These local commits are not pushed to GitHub. |

Docker evidence from the final run: both images built; PostgreSQL migrations and **56 tests passed**; `/login` returned 200; frontend-proxied PostgreSQL health returned 200; app services restarted and a request plus status history remained in the named PostgreSQL volume. The script removed only its uniquely named disposable stack and volume. Output: ignored `generated-artifacts/final-docker-audit.log`.

## Part 2 — Data and operations

| Requirement | Result and evidence |
|---|---|
| Database schema diagram | `docs/database-schema.md` is a Mermaid ERD for the 12 public tables. Compared with the live PostgreSQL `information_schema` and migrations. The older `docs/architecture.svg` remains a labelled midterm sketch, not the current DB diagram. |
| Reviewed migrations | `backend/migrations/001_initial.sql` through `004_request_deletion_event.sql`; migration 002's populated before/after count and original-column hash are recorded in `docs/migration-evidence.json` and `docs/schema.md`. Migration 004 was applied to development only. Docker applies all four migrations in the disposable database. |
| Create/read/update/delete | **Passed.** Create `POST /api/requests`; read `GET /api/requests` and `/api/requests/{id}`; update staff status `PATCH /api/requests/{id}/status` and category defaults; delete `DELETE /api/requests/{id}` is owner-only for `Submitted` requests. Delete preserves an event, removes request status history with the hard-deleted request, and denies foreign, staff and already-started deletion. Regression test: `test_request_crud_delete_is_owner_scoped_and_audited`. |
| Persistence across restart | **Passed in Docker.** The verifier creates a disposable request and history row, restarts both app services while keeping PostgreSQL up, then confirms both rows still exist. |

Development DB observation after applying migration 004: 2 residences, 120 rooms, 123 users, 4 categories, 100 requests, 198 status-history rows, 8 events. The 123 current user profiles include 122 original seeded users; no identity values were inspected for this audit. The profile count is not the evidence for Docker persistence; the disposable-volume restart probe is.

## Part 3 — Authentication and access control

| Requirement | Result and evidence |
|---|---|
| Real authentication | Replit OIDC code in `backend/auth.py` performs server-side signed-token verification, PKCE/state and session setup. The end-to-end browser journey used the native signed test issuer; **a real person's provider sign-in is still unverified**. |
| FastAPI scope | `backend/main.py` derives student scope from verified user ID and staff scope from assigned residence. Out-of-scope request IDs return 404; staff operations are role-checked server-side. |
| Access matrix | `docs/access-matrix.md`. |
| Five identity checks | Tests cover signature, issuer, audience, expiry and nonce rejection (`tests/test_api.py::test_identity_signature_issuer_expiry_audience_nonce`; `tests/test_auth_profiles.py::test_failed_identity_never_creates_profile`). Invalid identities do not get profiles/sessions. |
| Two-account isolation | Automated and browser checks use two different signed subjects in the same residence. Account B could not list or read A's request (404) and could not use staff analytics (403); a claimed staff role did not elevate it. A later sign-in retained A's profile/request. |

Additional controls tested: missing/expired session 401, CSRF, role-specific operations, cross-residence staff scope, row-lock/atomic status-history changes, and rejected forged owner/room/status fields.

## Part 4 — Repository workflow and events

| Requirement | Result and evidence |
|---|---|
| GitHub Issues backlog | **Outstanding.** Connected repository `TaryqLodge/fix-desk` currently has no Issues. The project has a local backlog at `docs/backlog.md`. |
| Protected `main` | **Not met.** GitHub API reports `main` is unprotected. |
| Tested/reviewed pull requests | **Outstanding.** GitHub has zero pull requests. Current work is on local `ticket/6-release`; there is no GitHub origin configured. Local automated tests do not count as an independent PR review. |
| Persistent events | **Passed.** PostgreSQL `events` records login, request creation, status changes, category-default changes, exports, and dashboard/detail views. `tests/test_api.py` verifies database writes and account scope; Docker uses persistent PostgreSQL volume storage. Request deletion detaches earlier request events and records `request_deleted`. |

## Outstanding manual submission steps

1. Create/confirm the GitHub Issues backlog, push the intended branch history to the right repository, protect `main`, and open PRs. Obtain actual independent reviews and preserve their evidence.
2. Perform a real Replit-provider sign-in and reviewer-led acceptance; verify the intended assessment student/staff identities and live publishing behavior. Synthetic test identities are not real assessment accounts.
3. Review and publish through Replit, then verify the production schema, login, two-account isolation, mobile layout and deployed health.
4. Complete any required peer/instructor feedback, physical-phone check, demo video, and final README/release evidence.

**Overall:** the core application and Docker/database/security checks pass locally. The external GitHub workflow, human/live acceptance and publication are not complete, so this audit does **not** claim the submission is fully complete.
