# Fixdesk V2 — six-ticket status

Original midterm backlog: `docs/midterm/backlog.md`. Supplied final backlog: `docs/final-kit/repo/docs/backlog.md`. The user's revised infrastructure instruction replaces external providers with Replit services; all security/testing/documentation obligations remain.

| Ticket | Implemented / actual evidence | Remaining human or external verification |
|---|---|---|
| 1 — PostgreSQL schema and fixtures | Six linked tables, safe identity sequences, exact seeded counts, seed rerun, original eight tests | None for development fixture implementation |
| 2 — Auth and isolation | Replit OIDC signature/issuer/audience/expiry/nonce, PKCE/state, hashed PostgreSQL sessions, automatic verified-student profiles, backend-only staff assignment, student/staff scope, 401/403/404 tests | Real-provider account walkthrough; existing assessment identities preserved |
| 3 — API and workflow | Validated create, server-owned identity/room/status, row-locked one-stage transitions, atomic history/event, filters and automated tests | Real screen/API walkthrough with provisioned users |
| 4 — Next.js UI | Existing chosen design ported to frontend/; API journeys/filters/errors/loading/empty states, CSRF and server logout, typecheck/build | Signed-in rendered UI and physical-phone verification |
| 5 — Populated migration/extras | Committed real pre-DDL snapshot; actual priority migration preserved count/hash; no nulls; scoped analytics/settings/CSV and PostgreSQL events tested | Live scoped-account checks after publishing |
| 6 — Release | Native Replit service production commands; actual Docker images/Compose execution; 37 passing tests; docs, env example and exact GitHub commands | Repository access/PRs, Publish click, real identities/live checks, peer/instructor review, video, final tag |

Do not treat pending release work as completed. No public signup, fake auth, runtime AI, notifications, payments, booking or uploads.
