# Civil Evaluator Frontend Design System

## Design direction

Corporate / modern engineering workspace. Prioritize legibility, tabular precision, restrained motion, and predictable navigation over decorative effects.

## Color tokens

| Token | Value | Intended use |
| --- | --- | --- |
| `--ce-primary` | `#102B46` | Navigation, primary actions, key headings |
| `--ce-secondary` | `#285B80` | Interactive accents and focus states |
| `--ce-canvas` | `#F4F7FA` | Application background |
| `--ce-surface` | `#FFFFFF` | Cards, forms, tables |
| `--ce-surface-muted` | `#EEF1F8` | Nested surfaces and table headers |
| `--ce-text` | `#181C21` | Main text |
| `--ce-text-muted` | `#626D78` | Secondary text |
| `--ce-border` | `#D8DEE6` | Standard borders |
| `--ce-amber` | `#D69A43` | Warning / attention accent |
| `--ce-success` | `#28734A` | Successful states |
| `--ce-danger` | `#BA1A1A` | Error states |

Do not introduce one-off brand colors in individual pages. Status colors must always be paired with a text label or icon.

## Typography

- Manrope: headings and metric figures.
- DM Sans: body copy, forms, labels, and tables.
- Use tabular numerals for quantities, dates, currency, and engineering values.
- Use explicit units and currency codes in all engineering and financial values.

## Layout and spacing

- Desktop: fixed 260px sidebar, sticky 72px header, fluid content area.
- Tablet: compact navigation and responsive 2-column grids.
- Mobile: slide-over navigation drawer, single-column content where needed, 44px-class touch targets.
- Base spacing scale: 4 / 8 / 12 / 16 / 24 / 32px.
- Cards: 8px radius, 1px border, restrained shadow.

## Motion

- Short state transitions (approximately 140ms).
- Surface transitions should be purposeful and non-looping.
- Respect `prefers-reduced-motion`.
- React Bits `SplitText` is used for the dashboard greeting and `SpotlightCard` for the dashboard module cards; do not apply animated text or pointer effects to dense engineering data or form labels.

## Component conventions

- Reuse `.primary-button`, `.outline-button`, `.text-button`, `.icon-button`, `.metric-card`, `.module-card`, `.projects-panel`, and shared form selectors.
- Reusable React primitives live in `frontend/src/components/ui.tsx`: `Button`, `Card`, `FormField`, and `DataTable`.
- Shared primitives are integrated in the calculation and rate-analysis workspaces, plus Reports, Settings, and Team & Members. The remaining App-managed forms retain their existing submit handlers and markup while using the common workspace form styling.
- Prefer the shared primitives for new calculation, costing, reporting, settings, and data-entry workflows. Preserve existing variant classes so page-level styles remain compatible during gradual migration.
- `DataTable` uses semantic table markup, column headers, a caption, tabular numeric alignment, and a horizontal overflow wrapper for narrow screens.
- Keep page-specific behavior in its existing React page/workspace component.
- Keep all palette values centralized in `frontend/src/styles.css` under the `--ce-*` custom properties.
- Page-level visual refinements live in `frontend/src/page-redesign.css`; keep those rules scoped to page/workspace classes and avoid duplicating design tokens.
- Workspace panels share consistent heading hierarchy, form focus/disabled states, record-row spacing, empty states, and mobile wrapping rules. Property cards, inspection records, document rows, finance records, calculator cards, and rate-analysis resources use the same surface and spacing language.
- Do not change calculation formulas, API contracts, authentication, or database behavior as part of visual redesign.

## Verification checklist

- `npm run build`
- Browser smoke test for login and dashboard.
- Desktop and mobile overflow checks.
- Mobile navigation open/close check.
- Navigate through every primary page without console errors.
- Run backend tests from the root `tests/` directory with `--import-mode=importlib` to avoid collisions with the archived UI reference project's duplicate test names.
- Run `tests/test_app_workflow.py` against an isolated in-memory SQLite database to verify signup, authenticated profile access, organization/project persistence, and calculation preview without touching the developer's local database.