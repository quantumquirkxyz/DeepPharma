# Web feature boundaries

- **Status:** Current informative architecture
- **Date:** 2026-12-27
- **Owner:** Project maintainer
- **Scope:** Structural boundaries extracted from `InventoryPanel.tsx` in Ticket
  #137
- **Verification:** Playwright equivalence suite before and after extraction,
  web unit tests, lint, typecheck, and production build

## Purpose

Ticket #137 decomposes the dashboard without changing its API transport. The
current fetch orchestration remains in `apps/web/app/InventoryPanel.tsx`;
feature components receive typed state and callbacks through the interfaces
below. Tickets #133, #132, #131, and #130 must replace transport only inside
their corresponding feature boundary.

Shared domain data types live in
`apps/web/features/shared/types.ts`. Feature folders must not import another
feature folder's implementation details.

## Public interfaces

### `features/auth/AuthPanel`

`AuthPanelProps`:

- `username`, `password`, and `authMessage`;
- `onUsernameChange(value)`;
- `onPasswordChange(value)`;
- `onSubmit(event)`.

The component owns only the login/session form presentation. #133 can replace
the auth request behind the parent callback without changing catalog,
inventory, or risk-alerts components.

### `features/catalog/CatalogFilterBar`

`CatalogFilterBarProps`:

- `filters: DashboardFilters`;
- `medicines: CatalogItem[]`;
- `centers: CatalogItem[]`;
- `onChange(field, value)`;
- `onSubmit(event)`;
- `onClear()`.

The component owns catalog selectors and the dashboard filter controls. #132
can replace catalog reads and filter-related transport while preserving this
interface.

### `features/inventory/InventoryFeature`

`InventoryFeatureProps`:

- inventory rows, catalog labels, selected update values, form message, and
  history state;
- `onMedicineChange`, `onCenterChange`, and `onStockChange`;
- `onSubmitUpdate(event)`;
- `onLoadHistory(inventoryId)`.

The component owns inventory listing, update form, optimistic-update feedback,
HTTP 409 feedback supplied by the parent, history, and provenance presentation.
#131 can replace inventory reads/writes behind these callbacks without changing
the other feature folders.

### `features/risk-alerts/RiskAlertsFeature`

`RiskAlertsFeatureProps` includes:

- visible alerts/predictions, catalog labels, inventory/prediction lookup maps,
  applied filters, risk counts, and stale-state status;
- selected alert/inventory/prediction and available transitions;
- alert history, review form state, review confirmation, and export message;
- `onQueryMediumAlerts()`;
- `onLoadAlertHistory(alertId)`;
- `onCloseAlert()`;
- `onReviewStateChange(value)`;
- `onReviewNoteChange(value)`;
- `onSubmitReview(event)`;
- `onExportAlerts()`.

The component owns risk summaries, prediction transparency, prioritized alerts,
alert detail/history, and transition presentation. #130 can replace risk and
alert transport behind these callbacks without modifying catalog or inventory
feature internals.

## Deliberate residual coupling

Strict independence is not complete in this structural Ticket:

1. `InventoryPanel.tsx` still owns the bearer token, one dashboard
   `Promise.all` request, shared loading/error state, applied filters, and
   abort controllers. Splitting those now would change transport timing and
   behavior, which is outside #137.
2. Risk-alert rows intentionally receive catalog and inventory lookup maps so
   the existing medicine/center labels and stale-inventory warnings remain
   identical.
3. The page retains the shared layout, summary cards, transparent-state legend,
   and the single dashboard error boundary.

These are explicit composition seams, not imports between feature internals.
The later domain Tickets may move their own fetch/state logic across these
interfaces, but must preserve the other feature contracts.
