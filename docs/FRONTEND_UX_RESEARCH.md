# Civil Evaluator Frontend UX Research

Research gathered with TinyFish on 18 December 2026.

## Sources reviewed

- HeadLight, Field Data Management for Construction Inspection: https://www.headlight.com/solutions/field-data-management
- BuildAEC, Field Management overview: https://help.buildaec.ai/modules/field-management/

The Revuesuite construction UX article surfaced in search but returned HTTP 404 when fetched, so it was not used as evidence.

## Findings translated into product decisions

1. **Project-scoped work:** Field records should be created from a project/property context and remain linked to the same source record, rather than copied between field and office modules.
2. **Capture once, reuse downstream:** Measurements, observations, photos and quantities should be attached to their project/property record so they can support review, valuations and reports without re-entry.
3. **Traceability matters:** Show record status, who is responsible, and the next action. Preserve the backend as the authority for approval, access and audit history.
4. **Field-first interaction:** Keep common actions visible, make forms short and clearly labelled, and ensure tables and controls remain usable on narrow screens.
5. **Workflow over screen count:** Organize navigation around the daily sequence—projects/assets, site work, valuation/reporting and administration—rather than exposing every detail/create screen as a separate menu item.
6. **Offline support is a future capability, not a UI claim:** Competitor research highlights offline capture, but Civil Evaluator should not advertise offline support until the backend and synchronization behavior actually implement it.

## Changes applied in the frontend

- Converted Team members from a Stitch-only reference to a native page using the existing organization member list/add/update/remove endpoints.
- Role options respect backend constraints: only owners can assign or manage administrator roles; owner membership cannot be changed from this page.
- Converted Organization settings to a native organization profile editor using the existing PATCH organization endpoint.
- Added responsive settings layout and clearer organization identity/access context.
- Preserved the existing Stitch exports, Firebase bearer-token flow, organization scoping and measurement calculation service.

## Validation

- Frontend production build: passed.
- Backend pytest: 53 passed, one Starlette/httpx deprecation warning.
- JavaScript language diagnostics: no diagnostics.
- Live authenticated browser checks remain blocked until Firebase Web App configuration and the API runtime are available.

## Follow-up research: inspection and evidence workflows

TinyFish sources reviewed:

- Fluix, Construction Inspection Software: https://fluix.io/industries/construction
- Lumiform, Construction Site Inspection Software: https://lumiformapp.com/app-uses/construction-site-inspection-software
- Visibuild, Punch List Management: https://visibuild.com/product/punch-list-management
- IndeForms, Construction Field Inspection: https://indeforms.com/solutions/construction

Common workflow patterns observed: capture findings in context, include severity and a precise location reference, preserve the recommendation with the finding, and make outstanding high-priority items visible to managers. Several products advertise offline operation; Civil Evaluator does not claim offline support because its current web/backend implementation has no verified offline synchronization.

Applied:

- Inspection register now shows organization-wide counts, open inspections, finding totals, high-priority totals, status/search filters and property/project context.
- Inspection details show condition, date, building/property context and the observation list.
- Observation creation captures component, defect type, severity, location reference, description and recommendation using the existing API.
- Document register now filters by project/property and uploads files with a document category and optional project/property linkage. The UI enforces the backend's 20 MB limit before upload.
- No new backend endpoints, schemas, calculation logic or offline behavior were introduced.