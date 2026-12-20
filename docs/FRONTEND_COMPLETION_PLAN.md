# Civil Evaluator — Complete Product & Frontend Delivery Plan

**Plan version:** 1.0  
**Updated:** 2026-12-18  
**Status:** In progress — implementation must follow the existing FastAPI contracts.

## 1. Plan score and assessment

| Assessment | Score | Reason |
|---|---:|---|
| Previous roadmap | **7/10** | The domain phases and security principles are strong, but the roadmap did not define page-level scope, measurable acceptance criteria, dependency gates, test evidence, or a clear distinction between the existing web client and a future Flutter client. |
| Revised delivery plan | **9.5/10** | Adds deliverables, dependency order, release gates, security and quality criteria, explicit current-state tracking, and a safe module-by-module migration strategy. |

The remaining 0.5 is intentionally reserved for validation against real users, actual API behavior, and production operations. A plan cannot honestly earn 10/10 before those checks have happened.

## 2. Product goal

Deliver a reliable, professional, organization-based civil engineering and property evaluation system. A team must be able to take a project from onboarding through land/property registration, buildings, floors, measurements, inspections, evidence, valuation, financial analysis, report review, and final report issue — with traceable data and strict organization isolation.

### Product principles

1. **Backend is authoritative:** FastAPI owns business rules, calculations, permissions, workflow transitions, and persisted records.
2. **Identity is verified:** Firebase Authentication handles user identity; FastAPI verifies Firebase ID tokens and resolves local membership.
3. **Tenant isolation is mandatory:** every organization-owned read and write is scoped and authorized server-side.
4. **No fake completion:** do not show success for placeholder, local-only, or unpersisted work.
5. **Preserve compatibility:** use existing endpoints and schemas; add reviewed migrations only when a genuine domain gap is proven.
6. **Incremental delivery:** complete and test one vertical module before moving to the next.
7. **Original design assets stay safe:** retain all 33 Stitch exports as references until their replacements are accepted.

## 3. Current verified baseline

| Area | Current state | Next action |
|---|---|---|
| Frontend runtime | Vite + vanilla JavaScript ES modules | Keep the current framework; do not introduce a React rewrite as part of this work. |
| Backend | FastAPI + PostgreSQL + SQLAlchemy/Alembic | Preserve existing route, schema, service, and migration contracts. |
| Authentication | Firebase client flow is coded; Web App config is missing in this workspace | Configure `VITE_FIREBASE_*` locally and verify real sign-in/token exchange. |
| Native frontend pages | Dashboard, Projects, Properties, Buildings, Floors; initial native API pages also exist for Measurements, Inspections, Documents, Valuations and Reports | Continue closing gaps, validate each form against schemas, and add detail/review/edit workflows where backend routes exist. |
| Other pages | Remaining routes still load Stitch HTML references | Replace in dependency order with native, API-backed pages. |
| Design identity | Navy/blue/amber system and new SVG logo | Apply consistently to all native pages and the remaining screen conversions. |
| Reference exports | 33 Stitch screen exports retained | Do not delete; use as visual and content references. |
| Automated checks | Previous baseline: frontend production build passed; backend suite reported 38 passing tests | Re-run after each meaningful change and add missing tests. |

This table is a baseline, not a claim that live Firebase login or authenticated end-to-end workflows have been verified.

## 4. Application-wide experience requirements

### 4.1 Brand and visual system

- Product name: **Civil Evaluator**.
- Descriptor: **Property & Engineering Intelligence**.
- Colors: deep navy `#102B46`, engineering blue `#285B80`, amber `#D69A43`, canvas `#F4F7FA`, white surfaces, neutral borders.
- Typography: DM Sans for interface text; Manrope for headings and key figures.
- Use the same logo lockup, spacing, icon language, button hierarchy, status colors, form controls, tables, cards, and dialog patterns throughout.
- Keep the interface restrained and technical: clear hierarchy, readable density, consistent units, no decorative clutter.

### 4.2 Global shell

- Responsive sidebar/navigation, active organization selector, page title, signed-in identity, sign-out, breadcrumbs where hierarchy requires them.
- Role-aware navigation and action visibility; backend permissions remain the actual security boundary.
- Global search where supported by real APIs; filters, sort, pagination, and clear-filter behavior for large registers.
- Toast/inline feedback, confirmation dialogs for destructive actions, unsaved-change warnings, and accessible modal focus handling.
- Shared skeleton/loading, empty, retryable error, offline/API unavailable, unauthorized, forbidden, and not-found states.
- Keyboard operation, visible focus, semantic labels, sufficient contrast, reduced-motion support, and mobile/tablet/desktop layouts.

### 4.3 Copy and content standards

- Use plain, specific English; avoid inconsistent capitalization, vague labels, spelling errors, and engineering jargon without context.
- Use consistent verbs: **Create**, **Save**, **Update**, **Archive**, **Restore**, **Review**, **Approve**, **Issue**, **Download**.
- Use consistent terms: **Property**, **Building**, **Floor**, **Measurement**, **Inspection**, **Observation**, **Valuation**, **Report**.
- Every field has a clear label, unit where applicable, required/optional indication, and useful validation message.
- Never display example values as if they were real customer data. Mark examples explicitly.
- Dates, currencies, areas, and measurement units must be explicit and consistently formatted.

## 5. Complete page and module inventory

Every page below must use real API data and support loading, success, empty, error, permission-denied, and responsive states where applicable.

### A. Identity and onboarding

1. Sign in.
2. Create account / registration.
3. Email verification and resend verification.
4. Forgot password / reset confirmation.
5. User profile and account settings.
6. Organization setup / create organization.
7. Organization switcher and membership context.
8. Invitation acceptance and membership status (if supported by backend; otherwise identify and implement the backend gap first).

**Acceptance:** Firebase sign-in, verified-email policy, token attachment, token expiry handling, sign-out, profile synchronization, and organization membership all work against the real backend. Missing Firebase configuration must show actionable setup guidance, not a fake login.

### B. Dashboard and projects

9. Organization dashboard and operational summary.
10. Project register with search, filters, status, and pagination.
11. Create project.
12. Project detail and edit.
13. Project team/assignment and milestones (only when corresponding backend capabilities exist).
14. Project archive/restore with confirmation and permission checks.

**Acceptance:** counts match persisted records; project create/edit/list/detail are connected; organization and project access rules are tested; dashboard quick actions lead to working workflows.

### C. Property, ownership, buildings, and floors

15. Property register.
16. Create/edit property.
17. Property detail with location and project context.
18. Ownership/title register and supporting references (backend gap check required).
19. Building register scoped to a property.
20. Create/edit building and building detail.
21. Floor register and floor detail/create/edit.
22. Building components/materials and floor-wise area details (backend gap check required).
23. Nepal cadastral/location details: province, district, municipality, ward, tole, kitta number, map sheet, boundaries, GPS, land use and area units where supported.

**Acceptance:** hierarchy is enforced (organization → project → property → building → floor); location and area units validate; no cross-tenant or cross-property records can be attached; CRUD is persisted and tested.

### D. Measurement and quantity take-off

24. Measurement register.
25. Create measurement / calculation workspace.
26. Measurement detail and calculation breakdown.
27. Formula/unit reference and conversion help.
28. Quantity take-off / BOQ view (only using supported persisted structures; identify API gaps before UI simulation).

**Acceptance:** frontend sends inputs to backend calculation services; results show formula, units, precision, and breakdown; saved results can be reopened; calculations are deterministic and covered by engineering test cases. No client-only authoritative calculations.

### E. Inspection and evidence

29. Inspection register.
30. Create inspection / schedule inspection.
31. Inspection detail and workflow status.
32. Checklist and condition assessment.
33. Observation/defect register and detail.
34. Photo/evidence capture and attachment management.

**Acceptance:** inspection, observation, and media links persist; file validation and authorization are enforced; evidence has metadata and meaningful captions; failed uploads can be retried without duplicate records.

### F. Documents

35. Document register with filters and metadata.
36. Upload document / upload progress.
37. Document detail, preview, and authorized download.
38. Document version/history where supported.

**Acceptance:** use controlled upload intents and private storage; validate file size/type; persist metadata; use short-lived authorized download URLs; prevent public bucket exposure and unauthorized cross-tenant downloads.

### G. Valuation and finance

39. Valuation register.
40. Create valuation.
41. Valuation detail and calculation breakdown.
42. Land valuation inputs/evidence.
43. Building replacement cost, depreciation, and condition adjustment.
44. Cost ledger.
45. Sales register and sale detail.
46. Profit/loss and transaction summary.
47. Valuation review/approval.

**Acceptance:** use backend calculations and fixed-precision monetary values; clearly show currency, valuation date, method, assumptions, rates, depreciation, evidence, and version; prevent unauthorized approval; never invent market rates or comparable evidence.

### H. Reports

48. Report register.
49. Create report / select property, project, and valuation.
50. Report preview.
51. Template/section configuration where supported.
52. Generate PDF.
53. Review and comments.
54. Approve and issue report.
55. Report revision/history and authorized download.

**Acceptance:** report data is a traceable snapshot; workflow is draft → review → approved → issued; issue permissions are enforced; issued versions are immutable; PDF output is readable and matches the selected data snapshot.

### I. Administration and governance

56. Team member register.
57. Invite/manage member and membership status.
58. Role and permission management (backend gap check required).
59. Organization profile/settings.
60. Units, rates, and valuation configuration (where backend supports versioning and authorization).
61. Audit log.
62. Notification center/preferences and delivery status.
63. Backup/retention/restore status (administrative operations only; no unverified claims of backup success).

**Acceptance:** least-privilege roles, auditable sensitive changes, no client-side security assumptions, and operational controls verified through backend tests and documented runbooks.

## 6. Delivery sequence and release gates

| Phase | Work | Exit gate |
|---|---|---|
| 0 — Baseline and safety | Confirm active workspace/branch, inventory routes/schemas, build/test baseline, secret hygiene, preserve Stitch references | Reproducible build/tests; route/schema map; no secret exposure or accidental deletion |
| 1 — Identity and shell | Firebase configuration, auth lifecycle, organization selection, design system, shared states/components | Real Firebase login and `/auth/me` verified; unauthorized/expired token behavior tested |
| 2 — Dashboard/projects | Finish project CRUD/detail, dashboard data, search/filter, project permissions | Project-to-dashboard journey passes integration and browser tests |
| 3 — Property/building/floor | Complete property and location; buildings, floors, components, ownership gaps | Full hierarchy CRUD and tenant isolation tests pass |
| 4 — Measurements | Measurement UI, backend calculation integration, formula/unit display, saved records | Unit/precision/deterministic calculation tests and saved-result round trip pass |
| 5 — Inspections/evidence | Inspection, observations, photos, checklists | Evidence upload/read authorization and inspection workflow tests pass |
| 6 — Documents | Upload intent, metadata, preview/download, version policy | File security, size/type, signed URL, and tenant access tests pass |
| 7 — Valuation/finance | Land/building valuation, depreciation, costs, sales, approvals | Decimal/method/version tests; domain review of calculation assumptions |
| 8 — Reports | Templates, generation, preview, review, issue, history | Generated PDF content and immutable issue workflow verified |
| 9 — Administration | Team, roles, settings, audit, notifications, backup/restore procedures | Permission matrix, audit assertions, notification retry, restore drill documented |
| 10 — Quality and production | Accessibility, responsive/browser tests, security/performance, observability, deployment/rollback | All release criteria in section 10 satisfied |

Do not skip a phase exit gate to make the screen inventory appear complete. If a backend capability is missing, record it as an API gap and implement it through reviewed schema/service/route/tests before connecting the UI.

## 7. Technical implementation rules

1. Keep the current frontend as Vite + vanilla JavaScript ES modules unless a separate, approved framework migration is planned. Do not mix React-only assumptions into this codebase.
2. Centralize API requests, Firebase token attachment, error normalization, and organization context.
3. Keep route/page renderers, reusable components, formatting/validation helpers, and API modules separated as the codebase grows; avoid a single unbounded `main.js`.
4. Use backend OpenAPI schemas and actual response shapes as the source for forms and tables. Never guess field names or enum values.
5. Use URL-aware routing or a consistent route registry; support refresh, back/forward, not-found, and direct links.
6. Every mutation has pending, success, validation, server-error, and retry behavior. Prevent double submission.
7. Use server pagination/filtering for large datasets when the API supports it; do not silently imply a local filter covers all records.
8. Format area, length, volume, and money with explicit units/currency; preserve backend decimal precision.
9. Keep original Stitch exports unchanged until each replacement page is accepted; then retain them as reference assets unless separately authorized to remove them.
10. Never put Firebase Admin keys, database credentials, or other private secrets in frontend configuration or Git.

## 8. Testing strategy

### Backend

- Unit tests for services, schemas, validation, calculations, and workflow transitions.
- Integration tests for each list/detail/create/update operation.
- Authorization tests for every role and sensitive mutation.
- Tenant-isolation tests: Organization A cannot list, read, update, delete, attach, or download Organization B resources.
- File tests: type/size validation, storage failure, expired URL, unauthorized access.
- Migration tests and backup/restore rehearsal for schema changes.

### Frontend

- Production build and static diagnostics on every module change.
- Component/utility tests for formatting, validation, state transitions, and error handling.
- API integration tests for success, empty, 400/401/403/404/409/422/500, network failure, and expired token.
- Browser tests for desktop, tablet, mobile, keyboard-only, focus management, and reduced motion.
- Accessibility checks for labels, contrast, headings, dialogs, keyboard use, and screen-reader status announcements.

### Critical end-to-end journeys

1. Register → verify email → sign in → create organization.
2. Create project → register property → add building → add floor.
3. Create measurement → calculate → save → reopen and verify.
4. Create inspection → add observations/photos → view evidence.
5. Upload document → preview → authorized download.
6. Create valuation → calculate → review/approve.
7. Generate report → review → approve → issue → download.
8. Invite/member-role workflow and permission denial for unauthorized actions.
9. Attempt cross-organization access for every major resource type and confirm denial.

## 9. Quality scorecard

Score each module 0–10 using evidence, not visual impressions alone:

| Dimension | Weight |
|---|---:|
| Functional completeness and real API persistence | 25% |
| Correctness of domain data/calculations | 20% |
| Security, permissions, and tenant isolation | 20% |
| UX, copy consistency, and responsive behavior | 15% |
| Automated tests and regression safety | 15% |
| Accessibility and operational observability | 5% |

**Release threshold:** at least 8.5/10 overall, no critical security/correctness failure, all phase exit gates passed, and all critical journeys green. Any tenant-isolation failure, exposed secret, incorrect financial/engineering calculation, or mutable issued report is an automatic release blocker regardless of average score.

## 10. Definition of done

A module is done only when:

- All page states and responsive layouts are implemented.
- Labels, help text, units, empty states, errors, and confirmations are reviewed.
- All actions use real, authorized backend endpoints and persist correctly.
- Loading, retry, validation, permission-denied, and not-found behavior is tested.
- Backend unit/integration/authorization tests and frontend build/tests pass.
- No secrets or sensitive personal data are logged or committed.
- Accessibility checks and at least one mobile and desktop browser journey pass.
- Documentation, API gaps, and known limitations are updated.

The whole product is ready only after all modules meet this definition and the production release gates pass.

## 11. Immediate prioritized backlog

### P0 — unblock real usage

- Obtain/configure Firebase Web App values in local `frontend/.env` without exposing them in chat or Git.
- Verify browser sign-in, email verification, token attachment, `/auth/me`, organization creation, and sign-out.
- Confirm Vite proxy and FastAPI base URL for the actual workspace/runtime.
- Audit current dashboard/project/property response schemas and finish edit/detail workflows.

### P1 — finish core property workflow

- Implement building register/create/detail/edit against `GET/POST /properties/{property_id}/buildings`.
- Implement floor register/create/detail/edit against `GET/POST /buildings/{building_id}/floors`.
- Verify property/building/floor schema fields and validation before creating forms.
- Add tenant/resource authorization and empty/error/loading states.

**Progress note (2026-12-18):** Native property register/create, building register/create, and floor register/create now call the verified FastAPI routes. The UI supports property/building selectors, Nepal cadastral/location fields, building construction/condition fields, floor level/area/use, empty states, retryable nested-list errors, and mobile selector styling. Backend currently has create/list only for buildings and floors; edit/delete are not represented as delivered capabilities.

### P2 — engineering workflow

- Implement measurement register/create/detail and `/measurements/calculate` integration.
- Implement inspection register/create/detail and observation management.
- Implement secure document upload, preview, and download.

### P3 — business delivery

- Implement valuation register/create/detail and calculation workflow.
- Implement costs/sales and report list/preview/generate/review/issue.
- Implement team, organization settings, profile, and audit workflows.

### P4 — release readiness

- Consolidate shared UI/API utilities and remove duplicate/inconsistent page code.
- Run full test matrix, browser journeys, accessibility, security, performance, backup/restore, and deployment rollback drills.
- Publish release notes and known limitations.

## 12. Risks and controls

| Risk | Control |
|---|---|
| Firebase Web config absent | Treat as an explicit blocker; never bypass authentication to make UI appear functional. |
| Frontend/backend schema mismatch | Inspect OpenAPI, schemas, and route tests before implementing each form. |
| Cross-tenant data leakage | Backend scope checks and negative tests for every resource and file route. |
| Engineering/valuation inaccuracies | Backend calculation services, decimal arithmetic, versioned assumptions, domain review, regression tests. |
| Stitch screens mistaken for finished features | Track native/API-backed status per page; iframe references do not count as implementation. |
| Monolithic frontend entry point | Extract modules incrementally without a framework rewrite. |
| Secret leakage | Keep `.env` and service-account files out of logs, patches, screenshots, and commits. |
| Destructive migration or loss of user work | Preserve branch/user changes and original Stitch exports; use reviewed Alembic migrations and backups. |

## 13. Progress tracking template

For every module, record:

- **Status:** Not started / In progress / Blocked / Verified.
- **Pages:** planned count, native count, API-connected count.
- **Endpoints:** exact routes and methods used.
- **Backend evidence:** schemas/services/tests reviewed.
- **Security:** roles and tenant-isolation tests.
- **UX:** loading/empty/error/permission/mobile/accessibility states.
- **Verification:** build, diagnostics, test counts, browser journey evidence.
- **Known gaps:** explicit blockers and next action.
- **Score:** 0–10 with evidence and reasons.

Never mark a page complete just because it renders or because its Stitch reference opens.