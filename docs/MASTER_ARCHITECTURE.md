# Civil Evaluator — Master Architecture

## 1. Product direction

Civil Evaluator is a web-first, organization-based civil engineering, property evaluation, inspection, valuation, and reporting platform.

- Current frontend: React + TypeScript + Vite (web application)
- Planned future client: Flutter mobile application using the same REST API
- Identity provider: Firebase Authentication
- Backend: FastAPI (Python)
- Primary local-development database: SQLite (Python built-in) via SQLAlchemy
- ORM: SQLAlchemy
- Schema migrations: Alembic
- File storage: private object storage (Firebase Storage or an S3-compatible provider), with metadata in SQLite
- API contract: REST/JSON, documented through OpenAPI/Swagger
- Deployment: HTTPS reverse proxy, separate frontend/backend environments, backed-up SQLite database file and private file storage

The backend is authoritative for business data, permissions, calculations, and report records. Firebase is authoritative for user credentials and identity verification.

## 2. High-level request flow

1. A user signs in or creates an account through Firebase Authentication in the React web application.
2. The web application obtains a short-lived Firebase ID token.
3. The web application sends the token as `Authorization: Bearer <ID_TOKEN>` to FastAPI.
4. FastAPI verifies the token with Firebase Admin SDK and obtains the stable Firebase UID and verified identity claims.
5. FastAPI resolves the local user and active organization membership from SQLite.
6. Every organization-scoped API checks membership, role, and resource-level permission before reading or changing data.
7. Files are uploaded to private object storage using controlled upload/download authorization. SQLite stores metadata, ownership, and access scope.
8. Audit events are recorded for sensitive actions.

Never put Firebase Admin service-account private keys in Flutter, source control, or client configuration. The Firebase Web API key is client configuration, not an Admin credential. Keep server secrets in environment/secret management.

## 3. Multi-tenant organization model

Primary ownership hierarchy:

Organization
  -> Organization Members / Roles
  -> Projects
      -> Project Members
      -> Properties / Land Parcels
          -> Buildings
              -> Floors / Building Components
              -> Measurements
              -> Inspections
                  -> Observations / Photos
          -> Valuation Records
          -> Documents
          -> Reports
          -> Costs / Sales

Rules:
- Every organization-owned record has a non-null `organization_id`.
- A user may belong to multiple organizations.
- Membership is explicit and can be active, invited, suspended, or removed.
- Project membership can further restrict access within an organization.
- Organization A must never read or mutate Organization B's records.
- Never trust an organization ID supplied by the browser without checking membership and resource ownership.
- Enforce tenant isolation in application queries and database constraints; SQLite does not provide PostgreSQL row-level security.

## 4. Roles and authorization

Initial organization roles:
- owner: organization ownership, billing/configuration, all organization data
- admin: member and organization administration
- project_manager: assigned project administration
- engineer: assigned engineering, measurement, inspection, and valuation work
- evaluator: assigned property evaluation and report preparation
- report_officer: report review, issue, and export
- viewer: read-only access to explicitly granted resources

Use permission-based authorization underneath roles. Example permissions:
- organization.members.manage
- projects.create / projects.read / projects.update / projects.archive
- properties.create / properties.read / properties.update
- buildings.manage
- measurements.manage
- inspections.manage
- documents.upload / documents.read
- valuations.calculate / valuations.approve
- reports.create / reports.review / reports.issue / reports.export
- finance.manage
- audit.read

Do not rely on hiding frontend buttons as security. Enforce permissions on every backend endpoint.

## 5. Functional modules

1. Identity and organization onboarding: register, login, logout, email verification, password reset, user profile, organization creation, invitations, memberships, roles, permissions.
2. Dashboard: organization/project statistics, pending work, recent activity, status summaries.
3. Project management: project details, client/contact details, assignments, milestones, status, search, archive.
4. Land/property management: parcel/plot details, ownership references, address, administrative location, GPS coordinates, area, boundaries, land use, documents.
5. Building information: building type/use, construction year/age, structure, foundation, roof, wall/floor materials, floor count, floor-wise area and components.
6. Measurement engine: length, area, volume, perimeter, floor/plinth area, quantity takeoff, unit conversion, formula/version tracking.
7. Inspection: checklists, condition ratings, defects, cracks, dampness, structural observations, recommendations, inspector, date, photos.
8. Document management: secure upload, metadata, PDF/image preview, scan workflow, optional OCR, versioning, access controls.
9. Valuation and finance: land valuation, building replacement cost, depreciation, condition adjustments, comparable evidence, costs, sale records, profit/loss. Calculation methods and rates must be configurable, versioned, and approved by domain experts.
10. Report management: templates, draft/review/approved/issued states, PDF generation, revisions, export, print, report history.
11. Administration: organization profile, member management, settings, units, valuation settings, audit log, retention and backup policies.

## 6. Initial relational data model

Identity and tenancy:
- users: id, firebase_uid (unique), email (normalized), full_name, phone, photo_url, is_active, created_at, updated_at
- organizations: id, name, legal_name, registration_number, contact details, address, status, created_at
- organization_members: id, organization_id, user_id, role_id, membership_status, joined_at; unique organization_id + user_id
- roles: id, organization_id (nullable for system roles), name, description
- permissions: id, key, description
- role_permissions: role_id, permission_id
- invitations: id, organization_id, email, role_id, token_hash, expires_at, accepted_at, invited_by

Projects and property:
- projects: id, organization_id, project_code, name, description, client details, status, dates, created_by
- project_members: id, project_id, user_id, project_role
- properties: id, organization_id, project_id, property_code, property_type, ownership_status, land_use, area, area_unit, address, status
- property_locations: id, property_id, country, province, district, municipality, ward, tole, latitude, longitude, cadastral references
- ownership_records: id, property_id, owner_name/reference, ownership_type, document_reference, valid dates

Buildings and engineering:
- buildings: id, organization_id, property_id, building_type, usage, construction_year, structure_type, foundation_material, roof_material, status
- building_floors: id, building_id, floor_label, floor_number, floor_area, area_unit, use_type
- building_materials: id, building_id, floor_id nullable, component, material, specification
- measurements: id, organization_id, project_id, property_id, building_id nullable, title, method, unit, result, formula_version, measured_by, measured_at
- measurement_items: id, measurement_id, label, dimensions/data, quantity, unit
- inspections: id, organization_id, property_id, building_id, inspector_id, inspection_date, status, overall_condition, summary
- observations: id, inspection_id, component, defect_type, severity, description, recommendation, location_reference

Files, valuation, reports, finance:
- documents: id, organization_id, property_id nullable, project_id nullable, document_type, storage_key, original_name, mime_type, size_bytes, checksum, uploaded_by, created_at
- attachments: id, document_id, parent_type, parent_id
- valuation_records: id, organization_id, property_id, valuation_date, method, status, land_value, building_value, total_value, currency, prepared_by, approved_by
- valuation_items: id, valuation_record_id, component, basis, quantity, rate, depreciation, amount, notes
- cost_records: id, organization_id, project_id, property_id nullable, category, amount, currency, date, description
- sales: id, organization_id, property_id, sale_date, asking_price, sale_price, currency, status, notes
- reports: id, organization_id, project_id, property_id, valuation_record_id nullable, report_number, template_id, status, version, storage_key, generated_by, issued_at
- report_templates: id, organization_id nullable, name, template_version, configuration, is_active

Governance:
- audit_logs: id, organization_id nullable, actor_user_id, action, resource_type, resource_id, timestamp, request_id, metadata
- app_settings: id, organization_id nullable, key, value, updated_by, updated_at

Use UUID primary keys for new domain tables unless there is a compelling compatibility reason. Add created_at/updated_at, foreign keys, indexes, uniqueness constraints, and soft-delete/archive fields where appropriate. Store monetary values as fixed-precision numeric values, never floating-point. Store measurements with explicit units. Define deletion/retention rules before implementing destructive operations.

## 7. API conventions

Base path: /api/v1

- GET /health
- GET /auth/me
- POST /organizations
- GET /organizations
- POST /organizations/{organization_id}/projects
- GET /organizations/{organization_id}/projects
- GET/PATCH/DELETE /projects/{project_id}
- GET /organizations/current
- PATCH /organizations/current
- GET /organizations/current/members
- POST /organizations/current/invitations
- GET/POST /projects
- GET/PATCH/DELETE /projects/{project_id}
- GET/POST /properties
- GET/PATCH /properties/{property_id}
- GET/POST /properties/{property_id}/buildings
- GET/POST /buildings/{building_id}/floors
- POST /measurements/calculate
- GET/POST /organizations/{organization_id}/measurements
- GET/POST /organizations/{organization_id}/inspections
- GET/POST /inspections/{inspection_id}/observations
- GET/POST /organizations/{organization_id}/documents
- GET /documents/{document_id}/download-url
- GET/POST /organizations/{organization_id}/valuations
- GET/POST /organizations/{organization_id}/costs
- GET/POST /organizations/{organization_id}/sales
- GET/POST /measurements
- GET/POST /inspections
- POST /inspections/{inspection_id}/observations
- POST /documents/upload-intents
- GET /documents/{document_id}
- GET/POST /valuations
- POST /valuations/{valuation_id}/calculate
- GET/POST /reports
- POST /reports/{report_id}/generate
- POST /reports/{report_id}/issue
- GET/POST /sales
- GET /audit-logs

Use pagination, filtering, sorting, consistent error responses, request IDs, and explicit response schemas. Validate all inputs on the server. Keep API versioning from the beginning.

## 8. Backend code organization target

app/
  api/v1/endpoints/
  core/ (settings, security, firebase, logging)
  db/ (base, session)
  models/
  schemas/
  services/
  repositories/
  permissions/
  storage/
  reports/
  tests/

The current repository already has top-level main.py, routes/, models/, schemas/, services/, database/, config/, and tests/. Do not perform a big-bang restructure. First stabilize the current layout, then migrate incrementally with tests and imports preserved.

## 9. Current web frontend organization

stitch_civil_evaluator_ui_ux_system/frontend/
  index.html
  src/
    main.js       (current application entry and page routing)
    style.css     (current shared design system and page styles)
  public/
    civil-evaluator-mark.svg
    stitch/       (33 preserved original screen references)
  .env            (local-only Firebase Web config; never commit)
  package.json

The current redesigned web client lives in `stitch_civil_evaluator_ui_ux_system/frontend/` and is currently implemented with Vite and vanilla JavaScript ES modules (not React). It uses Firebase email/password registration, login, email verification, password reset, organization onboarding, and an organization dashboard shell. Dashboard, project register/create, and property register/create have native API-backed implementations; other screen routes are still preserved Stitch HTML references pending incremental replacement. Do not assume that a Stitch iframe is a completed workflow. Keep Firebase Admin service-account credentials out of the frontend.

## 10. Future Flutter client organization

lib/
  app/
  core/ (config, routing, theme, networking, auth, errors)
  shared/ (widgets, models, utilities)
  features/
    authentication/
    organization/
    dashboard/
    members/
    projects/
    properties/
    buildings/
    measurements/
    inspections/
    documents/
    valuation/
    finance/
    reports/
    settings/

Use feature-first separation, typed API models, repository/service boundaries, centralized token attachment, route guards, and role-aware navigation. Frontend visibility is convenience only; backend permissions remain authoritative.

## 11. Security and operational requirements

- Verify Firebase ID tokens server-side with Firebase Admin SDK.
- Validate token issuer, audience, signature, expiry, and revocation policy.
- Resolve user by Firebase UID; never accept a client-supplied UID as proof of identity.
- Normalize emails and enforce unique constraints.
- Enforce organization and project scope on every query and mutation.
- Keep secrets out of Git; use environment variables locally and secret manager in production.
- Restrict CORS to known frontend origins in production.
- Use HTTPS, secure cookies only if cookie sessions are introduced, rate limits on sensitive endpoints, and safe upload validation.
- Use private storage and short-lived signed URLs where appropriate.
- Record security-relevant audit events without storing passwords, tokens, or private keys.
- Back up the SQLite database file and private files; test restoration.
- Add unit, integration, authorization, tenant-isolation, and end-to-end tests.
- Keep development, staging, and production Firebase/database projects separate.

## 12. Delivery roadmap

Phase 0 — Foundation: repository review, architecture documentation, environment/configuration standards, test baseline, Alembic baseline, API versioning, logging.
Phase 1 — Identity and tenancy: Firebase Admin verification, user sync, organizations, invitations, memberships, roles and permissions.
Phase 2 — Projects and dashboard.
  - Project CRUD, status lifecycle, search/filter, archive/restore policy, client details, project assignments and milestones.
  - Organization dashboard: live counts, active/completed work, pending actions, recent activity and role-aware quick actions.
  - Tenant isolation, project membership authorization, API and frontend integration tests.
Phase 3 — Property, location, building and floor data.
  - Owner/ownership register with multiple owners, share percentages, verification status and title-document references.
  - Land parcel register: Nepal province/district/municipality/ward/tole, kitta number, map sheet, area and area unit, boundaries, GPS and land use.
  - Building type/use, construction year/age, structure, foundation, roof, wall and floor materials; floor count, floor-wise areas and components.
  - Edit, search, archive, validation, document links and tenant/resource-level permission tests.
Phase 4 — Measurement and calculation engine.
  - Versioned formulas for length, area, perimeter, volume, floor/plinth area, quantity take-off and unit conversions.
  - Decimal precision, dimensional/unit validation, calculation breakdown, reproducible saved inputs/results and engineering test cases.
Phase 5 — Inspection, observations, photography and documents.
  - Inspection templates/checklists, condition grades, defects, recommendations, inspector/date and review workflow.
  - Secure multi-photo evidence, captions, timestamps, document metadata, previews, versions and optional OCR/scan extraction.
Phase 6 — Valuation, costs, profit and sale.
  - Configurable and versioned land/building rates, depreciation, condition adjustments, comparable evidence and valuation approvals.
  - Cost ledger, sale lifecycle, transaction costs, profit/loss and consistent currency/decimal handling.
Phase 7 — Report templates, PDF generation, review and issue workflow.
  - Organization templates, configurable sections, data snapshots, generated PDF versions, preview and download.
  - Draft -> review -> approved -> issued workflow, reviewer comments, revisions, issue permissions and immutable issued versions.
Phase 8 — Administration, audit, backups and notifications.
  - Organization settings, member invitations, project assignments, role/permission administration and settings.
  - Append-only audit events for sensitive actions, notification delivery/retry, backup scheduling, retention and tested restore procedures.
Phase 9 — Frontend integration, accessibility, responsive UX and end-to-end tests.
  - Complete the current Vite/vanilla-JavaScript web client against the stable versioned REST API. Flutter is a separate future client and must use the same API; do not introduce a framework rewrite as part of incremental page delivery.
  - Keyboard navigation, semantic labels, contrast, responsive layouts, loading/empty/error states and cross-browser coverage.
  - End-to-end journeys for authentication, tenant isolation, project-to-report workflows and file access.
Phase 10 — Production hardening and deployment.
  - Environment separation, secret management, HTTPS/CORS, rate limits, upload controls, dependency/security scans and least-privilege access.
  - Database migrations/backups/restore drills, observability, health checks, error reporting, performance/load testing and deployment/rollback runbooks.

## 13. Foundation implementation rules

1. Preserve existing user changes and current Git branch.
2. Do not read, print, or commit .env contents or service-account secrets.
3. Do not change existing production database schema manually; use reviewed Alembic migrations.
4. Do not remove the existing password registration flow until Firebase migration and compatibility plan is tested.
5. Add one module at a time, with schema, model, service, endpoint, permissions, tests, and API documentation.
6. Confirm the Flutter Web repository/workspace before editing frontend files.
