# GitHub status and exact commands

The current project initially had only Replit's backup remote, not a GitHub origin. The connected personal GitHub account returned **404** when queried for `cs102-final-taryq-lodge`. This can mean missing repository or missing visibility. No repository was created, pushed or PR opened on the user's behalf.

Local ticket branches/commits are stacked in order. After making the **private personal** repository available (do not overwrite a team repository), use GitHub CLI signed in as yourself:

```sh
gh auth status
OWNER="$(gh api user --jq .login)"
# Only if the repository does not exist:
gh repo create "$OWNER/cs102-final-taryq-lodge" --private
# The project has no origin; if you added one already, review it instead.
git remote add origin "https://github.com/$OWNER/cs102-final-taryq-lodge.git"
git push -u origin main
git push -u origin ticket/1-postgresql-schema ticket/2-auth-isolation \
  ticket/3-request-api ticket/4-nextjs-ui ticket/5-priority-extras ticket/6-release

gh pr create --repo "$OWNER/cs102-final-taryq-lodge" --base main \
  --head ticket/1-postgresql-schema --title "Ticket 1: PostgreSQL schema and fixtures" --body "Real PostgreSQL seed counts and pre-migration snapshot; preserve midterm."
gh pr create --repo "$OWNER/cs102-final-taryq-lodge" --base ticket/1-postgresql-schema \
  --head ticket/2-auth-isolation --title "Ticket 2: Verified authentication and isolation" --body "Replit OIDC PKCE, signed identity validation and private provisioning."
gh pr create --repo "$OWNER/cs102-final-taryq-lodge" --base ticket/2-auth-isolation \
  --head ticket/3-request-api --title "Ticket 3: Request API and atomic workflow" --body "FastAPI scoped requests, validation, atomic status/history and API tests."
gh pr create --repo "$OWNER/cs102-final-taryq-lodge" --base ticket/3-request-api \
  --head ticket/4-nextjs-ui --title "Ticket 4: Next.js UI" --body "Port chosen midterm design to real API journeys; remove simulated identity."
gh pr create --repo "$OWNER/cs102-final-taryq-lodge" --base ticket/4-nextjs-ui \
  --head ticket/5-priority-extras --title "Ticket 5: Populated priority migration and extras" --body "Preserved original-column hash; future-only category defaults, scoped analytics and CSV."
gh pr create --repo "$OWNER/cs102-final-taryq-lodge" --base ticket/5-priority-extras \
  --head ticket/6-release --title "Ticket 6: Native release and Docker verification" --body "Native Replit configuration, Docker execution evidence and honest release checklist."
```

Review and merge the stack in order, updating each next PR's base to `main` as appropriate. Local branch boundaries are work organization, not a claim each intermediate branch is a deployable final app.

Invite the instructor to the **personal private** repository after checking the assignment's required permission:

```sh
gh api --method PUT "repos/$OWNER/cs102-final-taryq-lodge/collaborators/ankushtalwar" -f permission=pull
```

The final tag remains pending. Only after live review, recorded video and completed README:

```sh
git switch main
git pull --ff-only origin main
git tag final-submission
git push origin final-submission
```
