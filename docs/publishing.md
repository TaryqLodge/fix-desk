# Publish Fixdesk through Replit

The user explicitly replaced the original Supabase/Vercel/Render requirement with native Replit infrastructure. No account at those providers is needed. This is a **server application**, not static publishing.

## Already configured

- Frontend service: production build `pnpm --filter @workspace/frontend run build`; run `pnpm --filter @workspace/frontend run start`.
- Backend service: build `uv sync --frozen`; run Uvicorn for `backend.main:app`, bound to the service `PORT`.
- Routes `/api`, `/docs`, `/health` go to FastAPI; other routes go to Next.js.
- Backend health check: `/api/health`.
- Runtime credentials: Replit-managed PostgreSQL `DATABASE_URL` and Replit OIDC client `REPL_ID`; no external provider key.
- No migrations, database seeding or provisioning run in production startup/build commands.

## User publishing steps

1. Confirm the new provider choice satisfies instructor requirements; the preserved kit named different providers. Confirm Option 1 approval and the actual LMS deadline.
2. In Replit's **Publish** tool use the configured server/Autoscale setup. Review both service commands, the resource estimate and account allowances. Existing Replit hosting/usage can carry charges; no extra paid service is introduced.
3. Review the development-to-production database schema diff. Replit applies that schema through Publish. Do not run the development migration tool against production. For the first publication, ensure the synthetic development fixtures are included using the database options shown by Publish; verify counts after publication rather than assuming them.
4. Ensure production receives the built-in database configuration and Replit Auth client context. Leave local-only `PUBLIC_ORIGIN` and `API_INTERNAL_URL` unset in Replit. They are only for local Docker/development. The runtime validates its callback host against Replit's supplied domain allowlist.
5. Click **Publish** yourself. Copy the actual resulting URL to README only after it exists. No live URL or completed publication is claimed yet.
6. On the live URL confirm `/api/health` says connected, `/docs` opens public interactive API documentation, and `/api/me` returns 401 before sign-in.
7. Have the five demo accounts log in privately. Each unprovisioned identity must be denied with 403 and recorded privately in `pending_identities`. Verify the person and map the subject to the appropriate existing local user in the database pane. Development mappings are data and do not automatically propagate to an existing production database.
8. Confirm Student A1 cannot retrieve Student A2 or B1 records through the screen, direct URL or API. Staff A cannot list/read/update residence B. Test creation, workflow conflicts, search, extras, sign-out and physical-phone layout.
9. Record the real live app/API URLs, demo video, actual account-isolation results and reviewer feedback. Only after user review and README completion create the final tag.

## Production mapping example (operator action only)

Use the production database pane privately. First inspect the verified subject in `pending_identities`, then map **that exact subject**, not an email or browser-provided ID:

```sql
UPDATE users SET auth_subject = (
  SELECT auth_subject FROM pending_identities WHERE auth_subject = 'VERIFIED_PENDING_SUBJECT'
)
WHERE id = 1001 AND auth_subject IS NULL
  AND EXISTS (SELECT 1 FROM pending_identities WHERE auth_subject = 'VERIFIED_PENDING_SUBJECT');
```

Replace the subject privately and choose the correct provisioned demo user. Review the affected-row count; it should be one. No actual subject belongs in Git. Sign in again after mapping. There is intentionally no public provisioning page.

## After publishing

Obtain the real production URL from Replit's deployment status; never treat a `.replit.dev` preview as the submitted URL. Re-publish future schema changes through the same Publish flow. Keep the final tagged version available until grading. No final tag, instructor invitation, live multi-account verification, or video has been fabricated.
