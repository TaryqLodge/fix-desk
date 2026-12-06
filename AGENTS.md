# Fixdesk V2 assignment instructions

- Preserve the user's own midterm prototype, seed generator/SQL, eight seed tests, feedback and assignment documents. The prototype in `artifacts/fixdesk/` is historical, not the active frontend.
- The current user-approved stack is **Next.js in frontend/, Python FastAPI in backend/, Replit PostgreSQL, Replit Auth, Replit Publish**. This explicitly supersedes Supabase/Vercel/Render requirements in the preserved final kit. Do not reintroduce those dependencies or simulated login.
- Authentication uses signed Replit OIDC identity verification (signature, issuer, audience, expiry, nonce), PKCE and state. Only privately mapped subjects may use a provisioned local account. No automatic role assignment, public signup, local passwords or trusted frontend identity fields.
- Assessment login should use two preconfigured student identities and one staff identity, with no residence-office onboarding or approval steps. Do not fake these identities or turn a public account/role choice into authorization. Preserve all five identity checks and the two-account isolation requirement.
- Students see their own requests, including within the same residence. Staff see only their residence. Out-of-scope IDs are 404. Staff advance one stage exactly. Resolved requests cannot change. Status/history/events share a transaction and row lock.
- Keep dependencies and cost low. No runtime AI, generated assets, notifications, payment, booking or uploads. Event tracking stays in PostgreSQL.
- Never commit secrets, fabricate test results, claim unperformed Docker execution, invent peer reviews or publish/tag without the user's action and review.
- Apply explicit, versioned migrations to development only. Snapshot and commit original-column evidence before altering populated requests. No drop/reseed to simulate a migration. **Never run DDL at app startup or during deployment builds.** Replit Publish handles production schema changes.
- Tests must use isolated rollback schemas or a separate test database, never seeded application rows. Run `pnpm test` for the combined suite. Maintain Dockerfiles and Compose plus honest local/run evidence.
- One branch/PR per supplied ticket where repository access allows. Otherwise document exact GitHub commands and pending work. Never tag `final-submission` until live review, video and README are complete.
