# Short final rubric audit

| Area | Current evidence / gap |
|---|---|
| Mandatory frontend/backend | Next.js in frontend/ and FastAPI in backend/; old sources preserved, no longer served |
| User-approved infrastructure | Replit PostgreSQL/Auth/Publish; original provider-specific kit preserved; instructor acceptance of the revised provider choice remains to confirm |
| Data and seed | Actual PostgreSQL 2 residences, 120 rooms, 122 users, 4 categories, 100 requests, 198 initial history rows; idempotent seed observed |
| Populated migration | Real pre-DDL committed count/hash; 100 unchanged old rows, normal non-null priority |
| Auth/security | Signed OIDC validation + PKCE/state/nonce; private account mapping; PostgreSQL sessions/CSRF; automated isolation tests pass; real accounts pending |
| Workflow | Own-account creation, scoped staff exact-next-stage transitions; row lock and atomic history/event; automatic tests pass |
| UI | Existing chosen design ported, API-backed journeys/filters/states and staff extras; signed-in/physical-phone walkthrough pending |
| Extras/events | Scoped true resolution-time mean, future-only defaults, open CSV, PostgreSQL event tracking; automated tests |
| Docker | Both images built and Compose stack actually ran; PostgreSQL migrations, 37 tests and HTTP checks passed; disposable resources cleaned |
| Test requirements | One command `pnpm test`; 37 observed passing cases including original 8 and PostgreSQL/API/identity cases |
| Docs/reuse/AI | Original docs/kit and own midterm preserved; README, AGENTS, env example, logs and gap list included |
| Git/release | Local ticket commits/branches; remote repository lookup 404, exact commands supplied; publication, real accounts, video, reviewer and final tag pending |

This is not a claim the assignment is submission-ready. Release requires the user's real-account/live review and recorded demo.
