# DeepPharma design system

This is a token layer in `app/globals.css`, not a new styling system or dependency. It
keeps the existing Spanish UI, route, selectors, and interaction behavior intact.

## Tokens

- **Neutrals:** `--color-neutral-1` through `--color-neutral-12`; both light and dark
  values are defined at the start. Use low steps for surfaces and high steps for text.
- **Accent:** `--color-accent-1` through `--color-accent-12` is the only accent family.
  `--color-accent-9` is the primary action/link color.
- **Semantic triplets:** `--color-success-{bg,border,text}`,
  `--color-warning-{bg,border,text}`, `--color-danger-{bg,border,text}`, and
  `--color-info-{bg,border,text}` are defined for both themes.
- **Typography:** `--font-body`; sizes are `xs`, `sm`, `md`, `lg`, `xl`, `2xl`, and
  `display`. Pair with the named tight/normal/relaxed line heights and regular,
  medium, semibold, or bold weights.
- **Spacing:** only `--space-4`, `--space-8`, `--space-12`, `--space-16`,
  `--space-24`, `--space-32`, `--space-48`, and `--space-64`.
- **Shape/elevation:** `--radius-sm`, `--radius-md`, `--radius-pill`; `--shadow-1`
  and `--shadow-2` are the only overlay shadows. Compact controls use
  `--control-height`, `--row-height`, and `--row-padding-inline`.

## State contract

Interactive controls use the existing native semantics and this visual contract:

| State | Contract |
| --- | --- |
| Default | Surface, border, and readable text establish the control type. |
| Hover | Move one step toward accent or neutral emphasis; never rely on color alone. |
| Active | Use the strongest pressed/selected treatment in the same family. |
| Focus-visible | Keep a clearly visible 3px ring/outline with offset; never remove it. |
| Disabled | Reduce emphasis and prevent interaction; retain readable contrast. |

The baseline already supplies focus-visible rules. Reduced motion remains honored,
and token consumers should preserve `prefers-contrast`/forced-colors system choices.
The existing button rules distinguish primary actions (the form/export/state/review
buttons and other buttons without `.button-secondary`) from secondary buttons. State
rules follow the base button declarations so their backgrounds and foregrounds win
the cascade. Hover selectors exclude disabled controls; disabled styles explicitly
cover both primary buttons and each existing secondary-button group.

Contrast ratios (normal text, computed from the declared colors):

| Presentation | Foreground on background | Ratio |
| --- | --- | ---: |
| Light primary | `#ffffff` on accent-9 `#1f6f8b` | 5.67:1 |
| Dark primary | `#0b3044` on accent-9 `#72bde4` | 6.65:1 |
| Dark primary hover | `#0b3044` on accent-8 `#58a9d5` | 5.29:1 |
| Light secondary | neutral-12 `#101214` on white `#ffffff` | 18.77:1 |
| Dark secondary | neutral-12 `#f5f7f9` on neutral-3 `#1d2024` | 15.23:1 |
| Light disabled button | neutral-9 `#495057` on neutral-4 `#e9ecef` | 6.90:1 |
| Dark disabled button | neutral-11 `#d0d5da` on neutral-4 `#25292e` | 9.90:1 |

Dark mode also pairs the existing form controls' neutral-12 text with neutral-3
surfaces (15.23:1). Dark focus-visible uses a light 3px offset outline (13.56:1
against neutral-3) and an inset contrast edge: primary foreground against accent-9
(6.65:1) or neutral-12 against neutral-3 (15.23:1) for secondary buttons.
Forced-colors uses the system CanvasText outline. Disabled state contrast is
retained rather than dimmed with opacity.

## Primitive grammar and coverage

The planned grammar follows **shadcn/ui**'s composable primitive vocabulary and
**Radix Colors**' 12-step scale/semantic separation. `Button`, `Card`, `Input`,
`Select`, `Table/list`, `Badge`, `Modal`, `Toast/Alert`, `EmptyState`,
`Skeleton/Loading`, and `Sidebar/Nav` are the named primitives. The current app
supports button, card-like panels, inputs/selects, lists, badges, alerts, empty
states, loading/error states, and navigation/header styling through existing
selectors. Modal, toast, skeleton, and sidebar are planned vocabulary only; this
task adds no feature or behavior.

Density is intentionally compact in the spirit of Linear lists. Metadata/status
restraint is directional from Vercel. Grouped form hierarchy is informed by the
verified Cal.diy source, while Supabase shell/empty-state direction is only a
general reference (exact hosted style was not verified). No gradients, blobs,
oversized hero, emoji, or mixed icon library are introduced; use current text and
native glyph patterns because the app has no icon dependency.
