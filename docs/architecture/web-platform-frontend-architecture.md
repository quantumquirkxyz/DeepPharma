# DeepPharma web platform frontend architecture

- Status: Ready for approval
- Date: 2026-12-23
- Owner: Project maintainer
- Scope: First-release public landing page and authenticated operational web application
- Verification: Review this handoff, approve the route/module boundaries, and validate the frontend, accessibility, API-contract and staging gates before implementation.
- Source: `ADR-009-web-platform-first-release.md` and `deep-pharma-web-platform-2026-12-23`
- Next consumer: `to-spec`

## Architectural decision

Keep the existing Next.js application as the web delivery boundary and organize
the frontend around two route families:

```text
Public experience
  /                 landing
  /how-it-works
  /security
  /documentation
  /contact
  /login

Authenticated application
  /app/dashboard
  /app/inventory
  /app/inventory/[inventoryId]
  /app/alerts
  /app/alerts/[alertId]
  /app/audit
  /app/settings
```

The public and authenticated families receive separate layouts. The
authenticated layout owns navigation, identity, current scope, session failure
and permission-aware navigation. It must not be duplicated in individual
screens.

## Frontend module boundaries

```text
apps/web/app/
  (public)/                  public routes and SEO content
  (auth)/                    login and authentication boundary
  app/                       authenticated route family
  components/
    ui/                      primitives and tokens
    layout/                  shell, sidebar, header, breadcrumbs
    feedback/                loading, empty, error, stale, forbidden
    data-display/            tables, badges, charts, pagination
  features/
    dashboard/
    inventory/
    alerts/
    risk/
    audit/
    auth/
  lib/
    api/                     typed API boundary and error normalization
    auth/                    session and scope helpers
    permissions/             capability checks for presentation
    formatters/              dates, numbers, domain labels
    telemetry/               redacted client events
```

Feature modules own screen composition and user-facing behavior. Shared
components own semantics, visual consistency and accessibility. API and
permission logic must not be reimplemented inside visual components.

## Server/client seam

- Route layouts and page shells establish navigation, metadata and non-sensitive
  structure.
- Interactive islands own filters, table selection, dialogs, charts and form
  transitions.
- The API client is the only browser-to-API seam and normalizes errors into
  safe user messages with trace IDs.
- Auth state and scope are centralized; feature screens receive a capability
  snapshot rather than parsing tokens.
- Remote data is never duplicated in multiple local stores without an explicit
  invalidation rule.
- No-JavaScript rendering must retain page identity, headings, navigation and
  an understandable fallback for critical reads.

## Primary interaction flow

```text
Login
  -> Dashboard
  -> Open critical pending alert
  -> Inspect signal, evidence, freshness and limitations
  -> Choose acknowledge / review / resolve / dismiss
  -> Confirm observation where required
  -> Receive pending / success / failure result
  -> Return to alert with updated audit history
```

Mutations use explicit intent, scope and affected resource. A stale version or
lost connection produces a conflict or unknown result; it must not be rendered
as success. Destructive or terminal actions require a consequence preview and a
cancel path.

## Screen contracts

### Landing

Explains the problem, audience, operational scope, limitations, security and
demo/login actions. It must not imply clinical validity or guaranteed stockout
prevention.

### Dashboard

Prioritizes critical and medium pending alerts, stale inventory, indeterminate
signals, affected centres and recent actions. Summary metrics are secondary.

### Inventory

Provides scoped search, filters, freshness state, stock value, medicine, centre,
source and last update. Detail exposes history and provenance.

### Alert detail

Shows alert state, level, operational origin, model/baseline version, generated
time, horizon, limitations, affected inventory and permitted transitions.

### Audit

Shows only the audit scope permitted to the current user. Administrative views
must not leak restricted payloads into client logs or error messages.

## State model

Every screen defines these states:

```text
loading
ready
empty
error
permission-denied
stale
conflict
offline-or-unknown
```

Every mutation defines:

```text
idle -> submitting -> acknowledged | failed | unknown
```

`unknown` means the client cannot establish whether the server committed the
operation. The UI must offer safe reconciliation, not an automatic duplicate
retry.

## Design system direction

Use the existing token foundation and consolidate it into semantic tokens:

- `surface`, `surface-raised`, `border`, `text`, `text-muted`;
- `accent`, `focus`, `success`, `warning`, `danger`, `info`;
- risk tokens for `critical`, `medium`, `low`, `indeterminate`;
- spacing scale, radius scale, typography scale and elevation;
- motion tokens with a zero-motion path.

Required shared components:

- `Button`, `LinkButton`, `IconButton`;
- `TextField`, `Select`, `DateField`, `FormField`;
- `Badge`, `StatusBadge`, `RiskBadge`;
- `Card`, `Panel`, `SectionHeading`;
- `DataTable`, `EmptyState`, `Skeleton`, `InlineError`;
- `AlertBanner`, `Toast`, `Dialog`, `Drawer`;
- `Pagination`, `Breadcrumbs`, `Tabs`;
- `AppShell`, `Sidebar`, `TopBar`, `ScopeSelector`.

Risk color is never the only encoding. Use text labels, icons and accessible
names.

## Accessibility contract

- Use native semantics before ARIA.
- Each route has one meaningful `h1`.
- Tables expose captions, column headers and row context.
- Dialogs trap focus, support Escape, announce their title and restore focus.
- Async results use a polite live region; critical failures use an assertive
  message only when necessary.
- Focus remains visible and is not obscured by fixed navigation.
- Keyboard order follows visual and task order.
- Reduced motion disables non-essential transitions.
- Forced-colors and zoom must preserve status meaning and action discoverability.
- Authentication errors are associated with fields and do not rely on color.

## Browser and device targets

The initial compatibility matrix is:

- Chromium, Firefox and WebKit in CI;
- desktop keyboard and pointer;
- touch tablet;
- narrow mobile viewport;
- screen-reader smoke validation on the supported development environment;
- reduced-motion and forced-colors checks.

Exact browser versions remain CI configuration decisions, not architecture
claims.

## Test and fixture strategy

- Unit: formatters, permission helpers, state reducers and error normalization.
- Integration: feature screens against deterministic API handlers.
- E2E: login, dashboard triage, alert mutation, scope denial and audit history.
- Visual: landing, dashboard, inventory and alert detail at desktop, tablet and
  mobile breakpoints.
- Accessibility: keyboard flow, focus contract, accessible names, form errors,
  table semantics, contrast and reduced motion.

Fixtures must cover loading, empty, error, forbidden, stale, conflict,
offline/unknown, success, double-submit and cancel-during-commit.

Proposed initial budgets:

- route interaction feedback: visible within 100 ms for local state changes;
- critical read response UI: skeleton immediately and meaningful content target
  under 2.5 s on staging;
- no animation is required for task completion;
- no critical route may regress in accessibility or authorization tests.

These are proposed acceptance targets and require measurement during
implementation.

## Rejected alternatives

1. **One monolithic `InventoryPanel` for all screens:** rejected because it
   mixes auth, data fetching, filtering, mutations and presentation.
2. **Separate frontend application before the first release:** rejected because
   the current modular-monolith boundary is sufficient and a split would add
   deployment and contract overhead.
3. **Client-only protection:** rejected because authorization must be enforced
   by the API; client checks only shape navigation and feedback.
4. **Dashboard-first analytics:** rejected because the primary job is alert
   triage.

## Approval blockers

- Confirm exact API contracts for current-user profile, pagination, scope,
  dashboard aggregation and mutation conflict responses.
- Confirm organization permission semantics with stakeholders.
- Confirm landing-page content ownership and brand assets.
- Revalidate the engineering preflight after this architecture is accepted.
