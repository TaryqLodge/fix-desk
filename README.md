# Fixdesk

A responsive, local-only prototype for reporting and tracking maintenance issues in student accommodation. Built for the CS102 midterm assignment.

## Try the prototype

The app opens to the student dashboard. The top bar switches between seeded demo students and residence staff; this is simulated role selection, **not authentication**.

Choose a dashboard layout by adding a query parameter:

- `?variant=a` — task-first summary and compact request list (default)
- `?variant=b` — request cards with descriptions and stage progress
- `?variant=c` — minimal request list

The same five screens and data are shared by all variants: student dashboard, new request, confirmation, request details, and staff dashboard.

Requests and status changes are saved in browser localStorage. Student and staff views in the same browser share updates; data is not sent to a server or synced between devices. Seed users are fictional examples. Do not enter sensitive information.

## Run in Replit

Open the Fixdesk preview in this Replit project. The managed web workflow supplies the required `PORT` and `BASE_PATH`.

## Build and checks

```sh
python backend/seed.py
python -m unittest discover -s tests -v
python scripts/export-seed.py
pnpm --filter @workspace/fixdesk run typecheck
PORT=25099 BASE_PATH=/ pnpm --filter @workspace/fixdesk run build
```

The Python seed tests check the required fixture counts, relationships, history, and idempotence. The export script runs the supplied PostgreSQL-compatible schema and deterministic seed generator against in-memory SQLite, then writes the original six-table fixture data to `artifacts/fixdesk/src/seed-data.json`.

## Assignment documents

- `docs/Fixdesk_Part_2.docx` — supplied Part 2 assignment document
- `docs/prd.md`, `docs/backlog.md`, `docs/architecture.md` — supplied planning documents
- `docs/design-review.md` — three-variant Nielsen heuristic inspection
- `docs/peer-review.md` — pending actual reviewer feedback; no fictional feedback is included
- `docs/prototype-test-results.md` — actual seed, typecheck, build, and store-check results
- `docs/publishing.md` — static publishing steps and limitations

## Publishing

This frontend-only prototype is configured for static publishing. See [`docs/publishing.md`](docs/publishing.md) for the build directory, command, cost notes, and demo limitations. Publishing does not make localStorage data shared or persistent across devices.
