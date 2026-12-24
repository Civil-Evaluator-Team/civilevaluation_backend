---
name: "Civil Evaluator"
description: "Enterprise civil engineering and property evaluation design system built for precision, structural clarity, and daily field-to-office workflows."
---

## Overview

Civil Evaluator is an organization-based civil engineering and property evaluation platform used by engineering firms, property evaluators, surveyors, project managers, and report officers. The interface embodies **Corporate / Modern** engineering restraint: reliable, structured, high-legibility, and free of decorative clutter.

Every layout prioritizes tabular precision, transparent numerical breakdowns, clear status hierarchy, and responsive usability from desktop workstations to tablets and mobile devices during field inspections.

## Colors

The palette preserves Civil Evaluator's authoritative engineering identity: **Deep Navy** (`#102B46`) anchors navigation and primary actions, **Engineering Blue** (`#285B80`) drives secondary interactive controls and active states, **Light Background** (`#F4F7FA`) provides a calm, low-glare workspace canvas, and **White Surface** (`#FFFFFF`) elevates structured cards, tables, and forms. **Muted Amber** (`#D69A43`) and **Success Green** (`#28734A`) are reserved strictly for status, inspection severity, and financial or report workflow states.

- **Never use color alone** to communicate status, severity, or validation; always pair semantic hues with a text label, icon, or badge.
- **No gradients or neon accents.** Surfaces rely on crisp 1px borders (`outline-variant`) and subtle tonal separation between `surface` (`#F4F7FA`) and `surface-container-lowest` (`#FFFFFF`).

```yaml
colors:
  deep-navy: "#102B46"
  engineering-blue: "#285B80"
  light-background: "#F4F7FA"
  white-surface: "#FFFFFF"
  muted-amber: "#D69A43"
  success-green: "#28734A"
  primary: "#102B46"
  on-primary: "#FFFFFF"
  primary-container: "#EAF1FF"
  on-primary-container: "#001D36"
  secondary: "#285B80"
  on-secondary: "#FFFFFF"
  secondary-container: "#E7F2FF"
  on-secondary-container: "#001E31"
  surface: "#F4F7FA"
  surface-container-lowest: "#FFFFFF"
  surface-container-low: "#EEF1F8"
  surface-container: "#E0E2EA"
  on-surface: "#181C21"
  on-surface-variant: "#43474D"
  outline: "#74777E"
  outline-variant: "#C3C6CE"
  success: "#28734A"
  on-success: "#FFFFFF"
  success-container: "#E3F5EB"
  on-success-container: "#00391E"
  warning: "#D69A43"
  on-warning: "#291800"
  warning-container: "#FFEEDD"
  on-warning-container: "#452B00"
  error: "#BA1A1A"
  on-error: "#FFFFFF"
  error-container: "#FFDAD6"
  on-error-container: "#410002"
```

## Typography

Civil Evaluator pairs **Manrope** for headings and metric figures with **DM Sans** for body copy, form controls, and table cells, and **Source Code Pro** for engineering codes, parcel numbers, GPS coordinates, and calculation formulas.

- All numeric metrics, currency values, areas, lengths, percentages, and table figures use `tabular-nums` (`font-variant-numeric: tabular-nums`) for vertical column alignment.
- Display and headline levels above `32px` include `-mobile` counterparts for responsive field use.

```yaml
typography:
  display-lg:
    fontFamily: "Manrope"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Manrope"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Manrope"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Manrope"
    fontSize: 20px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.1px
  headline-sm:
    fontFamily: "Manrope"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Manrope"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  body-lg:
    fontFamily: "DM Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "DM Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "DM Sans"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "DM Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "DM Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "DM Sans"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.3px
  mono-md:
    fontFamily: "Source Code Pro"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Source Code Pro"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Civil Evaluator uses a **Fluid Workspace Grid** anchored by a persistent application shell:

- **Desktop (`>= 1024px`):** Fixed `260px` left navigation sidebar in `deep-navy` (`#102B46`), sticky `64px` top header (`white-surface`) with organization switcher, breadcrumb, page title, and user profile menu, and a fluid main content area on `light-background` (`#F4F7FA`) with `24px` page padding and a 12-column CSS grid (`16px`–`24px` gutters).
- **Tablet (`768px–1023px`):** Collapsible navigation sidebar (compact icon rail or slide-over), 6-column / 8-column responsive grid, `20px` page padding.
- **Mobile (`< 768px`):** Slide-over mobile navigation drawer triggered from the top header, single-column stacked layout with `16px` page padding, touch-friendly `44px` minimum interactive targets for field inspections.

A strict `4px` / `8px` base spacing scale ensures alignment across form rows, table cells, and KPI cards.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 32px
  page-margin: 24px
  page-margin-mobile: 16px
```

## Elevation & Depth

Hierarchy is communicated through **tonal surface contrast and crisp 1px borders** (`outline-variant: #C3C6CE`), rather than heavy drop shadows:

- **Base Canvas:** `surface` (`#F4F7FA`)
- **Cards, Panels, Tables:** `surface-container-lowest` (`#FFFFFF`) with `1px solid` `outline-variant` border and restrained shadow (`0 1px 2px rgba(16, 43, 70, 0.04)`).
- **Table Headers & Nested Wells:** `surface-container-low` (`#EEF1F8`)
- **Modals & Popovers:** `surface-container-lowest` (`#FFFFFF`) with `1px solid` `outline-variant` and subtle elevation shadow (`0 12px 32px rgba(16, 43, 70, 0.12)`). No `backdrop-blur` or glassmorphism.

## Shapes

Architectural, disciplined corner radii reinforce precision:

- **Buttons, Inputs, Selects, Badges:** `6px` (`DEFAULT`) or `4px` (`sm`) for compact table badges and chips.
- **Cards, Data Tables, Modals:** `8px` (`md`) — never oversized pill-shaped cards.
- **Status Pills & Avatars:** `9999px` (`full`) when circular or pill-shaped status dots are needed.

```yaml
rounded:
  sm: 4px
  DEFAULT: 6px
  md: 8px
  lg: 12px
  full: 9999px
```

## Motion & Micro-interaction

Motion is crisp, mechanical, and purposeful. Interactive state transitions (hover, focus ring, tab switch) complete in `100ms`–`150ms`. Drawers and modal dialogs enter over `200ms` with deceleration and exit over `150ms`. Nothing loops or bounces, and `prefers-reduced-motion` is respected.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 200ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone of voice:** Direct, factual, and engineering-grade. Avoid marketing buzzwords, exclamation marks, or conversational filler.
- **Capitalization:** Sentence case for page titles, form labels, table headers, and button actions; Title Case only for proper nouns, organization names, and navigation section headings.
- **Button & action labels:** Verb + object naming the outcome (`Create Project`, `Add Property`, `Record Measurement`, `Upload Document`, `Issue Report`).
- **Numbers, dates, and units:** Always display explicit units (`sq. ft.`, `m²`, `m`, `NPR`, `USD`, `%`). Use ISO or unambiguous dates (`17 Dec 2026`). Distinguish length, area, volume, rate, currency, and percentage clearly.
- **Empty, loading, and error states:** State clearly what is missing or failed and provide a concrete next action (`No inspections recorded for this building yet. Schedule Inspection.`).

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
- **Modal** → `@components/modal.html` — `modal-standard`, `modal-alert`, `modal-drawer`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`

## Applied frontend update — 18 December 2026

The live Vite frontend now applies the following refinements on top of the original Stitch visual language:

- **Workspace shell:** narrower 256px desktop navigation, clearer active-route marker, less translucent header treatment, and a wider content canvas.
- **Mobile navigation:** the large two-column navigation block is replaced with a compact, horizontally scrollable workflow rail beneath the brand. This keeps the active page and organization controls closer to the top of the screen during field use.
- **Reading hierarchy:** page headings, KPI values, table headers, table cells, supporting text, and form controls have more legible sizing and consistent weight.
- **Data density:** tabular figures are enabled globally; data tables gain sticky headers inside their scroll containers, clearer hover feedback, and better wrapping on desktop while retaining a deliberate horizontal scroll width on small screens.
- **Touch targets:** primary actions, navigation links, form controls, and organization controls have larger minimum heights.
- **Accessibility:** visible keyboard focus is standardized; status colors continue to be paired with text; reduced-motion preferences are respected.
- **Typography:** DM Sans and Manrope remain the primary families; Source Code Pro is available for identifiers, technical codes, and measurement values.

### Research basis

The redesign was informed by TinyFish web research and the following references:

- W3C, [WCAG 2.2 Quick Reference](https://www.w3.org/WAI/WCAG22/quickref/) — semantic labels, adaptable structure, keyboard operability, visible focus, and contrast requirements.
- IBM Carbon Design System, [Data Table usage](https://carbondesignsystem.com/components/data-table/usage/) — data tables as task surfaces that need clear hierarchy, predictable interactions, and responsive handling.
- DaaSaign, [The Ultimate SaaS Design System Guide](https://www.daasign.io/topics/saas-design-system) — semantic design tokens, composable patterns, and accessibility as a system-level requirement.

### Implementation boundary

This is a presentation and interaction-layer update only. Existing API contracts, Firebase authentication, organization scoping, backend permissions, and the measurement calculation engine remain unchanged. Original Stitch exports remain preserved under `public/stitch`.
