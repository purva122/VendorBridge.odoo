# VendorBridge

A full Procurement & Vendor Management ERP for organizations to manage vendors, RFQs, quotations, approvals, purchase orders, and invoices.

## Run & Operate

- `pnpm --filter @workspace/api-server run dev` — run the API server (port 5000)
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from the OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- Required env: `DATABASE_URL` — Postgres connection string, `SESSION_SECRET` — JWT signing secret

## Stack

- pnpm workspaces, Node.js 24, TypeScript 5.9
- Frontend: React + Vite + Tailwind CSS + shadcn/ui, wouter routing, TanStack Query
- API: Express 5
- DB: PostgreSQL + Drizzle ORM
- Auth: JWT (bcryptjs + jsonwebtoken), token stored in localStorage as `vendorbridge_token`
- Validation: Zod (`zod/v4`), `drizzle-zod`
- API codegen: Orval (from OpenAPI spec)
- Charts: Recharts (reports/analytics)
- Build: esbuild (CJS bundle)

## Where things live

- `lib/api-spec/openapi.yaml` — source-of-truth OpenAPI spec (all 10 modules)
- `lib/db/src/schema/` — Drizzle schema files (users, vendors, rfqs, quotations, approvals, purchase_orders, invoices, activity_logs)
- `lib/api-client-react/src/generated/api.ts` — generated React Query hooks
- `lib/api-zod/src/generated/api.ts` — generated Zod validation schemas
- `artifacts/api-server/src/routes/` — Express route handlers per module
- `artifacts/api-server/src/lib/auth.ts` — JWT sign/verify helpers
- `artifacts/api-server/src/middlewares/requireAuth.ts` — Bearer token middleware
- `artifacts/vendorbridge/src/pages/` — all frontend pages

## Architecture decisions

- JWT-based auth (not Clerk) — spec required email/password login with 4 roles (admin, procurement_officer, vendor, manager)
- Token stored in `localStorage` under key `vendorbridge_token`; custom-fetch reads it via `setAuthTokenGetter`
- Orval codegen from OpenAPI spec — hooks and Zod schemas auto-generated, never write manually
- All list hooks take params directly, not wrapped in `{ params: ... }` — e.g. `useListVendors({ status: 'active' })`
- Activity logs are fire-and-forget (non-fatal) — write failures don't block main operations

## Product

- **Vendor Management** — register, search, filter, and rate vendors by category and status
- **RFQ Workflow** — create RFQs with line items, assign vendors, receive and compare quotations
- **Approval Workflow** — multi-step approval queue for procurement officers and managers
- **Purchase Orders** — auto-generated PO numbers from selected quotations
- **Invoicing** — generate, send (simulated), and track invoices with print layout
- **Analytics** — recharts dashboards for spending by category, vendor performance, procurement trends
- **Audit Logs** — full activity timeline of all system actions

## User preferences

- No emojis in the UI
- Professional, authoritative design — navy/slate blue palette

## Gotchas

- After changing the OpenAPI spec, always run `pnpm --filter @workspace/api-spec run codegen` before typechecking
- The generated Orval hooks pass query params as the first argument directly: `useListVendors({ status })` not `useListVendors({ params: { status } })`
- DB schema push: `pnpm --filter @workspace/db run push`
- `SESSION_SECRET` env var is used for JWT signing; falls back to a hardcoded dev key if missing

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
