# Site Mapping Prototype v1

## User workflow

The Site Map & Area workspace supports two drawing modes:

- **Click to draw:** On desktop, Leaflet-Geoman Free creates a polygon from clicked vertices. The user finishes with the Finish boundary button, Enter, or double-click. On touch-first devices, each map tap adds a vertex so the workflow remains reliable on phones and tablets.
- **Freehand:** The user presses and drags on the map. Pointer events capture a sketch on desktop and touch devices. The sketch is simplified automatically before it is added to the boundary.

Both modes create the same ordered `SurveyPoint[]` model. The existing point editor, draggable markers, Nepal area units, geometry validation and CSV export continue to use this common model.

## Simplification and validation

`simplifyBoundary` in `frontend/src/lib/siteGeometry.ts` applies a closed-ring Ramer–Douglas–Peucker simplification in a local metre-based projection. The freehand workflow tries a set of tolerances and accepts the first result that:

- has at least three distinct vertices;
- does not exceed the 500-vertex boundary limit; and
- passes the existing `validateBoundary` checks.

If no candidate is valid, the sketch is rejected with a message asking the user to draw a clearer, non-crossing outline. Simplification does not establish cadastral accuracy or correct an invalid survey.

## Editing controls

- Point markers can be selected, dragged and configured by name or coordinates.
- Add/delete and coordinate changes are recorded in an in-memory history.
- Undo and redo retain up to 80 boundary states.
- Measurements and export availability are recalculated from the current geometry.

## Current limitations

- Boundary points and names are held in frontend memory only; refreshing the page clears them. Property-linked, organization-scoped persistence is a later phase.
- Touch-first click drawing uses tap-to-add rather than Geoman's polygon draw mode.
- Freehand simplification is intended for convenient sketch cleanup, not survey-grade precision. Users must verify boundaries against authoritative survey information before legal, valuation or design use.
- Public OpenStreetMap tiles and Nominatim search remain subject to their respective usage policies and availability.

## Verification

From `frontend/`:

```bash
npm run build
npx playwright test --workers=1 --trace=off --reporter=line
```

The browser suite covers desktop and mobile click drawing, desktop mouse freehand, mobile touch freehand, automatic point reduction, point editing/deletion, undo/redo, search placement and existing dashboard workflows.