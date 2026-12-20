# Measurement and calculation engine

**Engine version:** 2.0

The measurement engine uses decimal arithmetic and explicit units. It is a quantity-calculation aid, not a substitute for a licensed engineer's design, site verification, or a jurisdiction-specific bill-of-quantities measurement specification.

## Supported calculations

| Type | Formula / method | Output |
|---|---|---|
| length | length × quantity | length |
| rectangle_area | length × width | area |
| triangle_area | base × height ÷ 2 | area |
| heron_triangle_area | √[s(s-a)(s-b)(s-c)] | area |
| circle_area | πr² | area |
| trapezoid_area | (a+b)h ÷ 2 | area |
| rectangular_volume | length × width × height/depth | volume |
| excavation_volume | length × width × excavation depth | volume |
| concrete_volume | length × width × concrete depth | volume |
| rectangle_perimeter | 2(length+width) | length |
| circle_circumference | 2πr | length |
| wall_area | (length × height − openings) × faces | area |
| plaster_area | (length × height − openings) × plastered faces | area |
| brickwork_volume | (length × height − openings) × thickness | volume |
| brick_count | net wall area ÷ brick module face area, plus waste | pieces |
| steel_bar_weight | d²/162 × bar length × quantity | kg |
| paint_litres | area ÷ coverage × coats × (1+waste) | litres |

## Unit handling

- Linear dimensions within one geometry/takeoff calculation must use the same `dimension_unit`.
- Area deductions such as `opening_area` must use the squared version of that unit.
- Volume outputs are calculated from the declared linear unit cubed.
- Saved measurements retain both the source `dimension_unit` and the output `unit`.
- Unit conversion is available at `POST /api/v1/measurements/convert` for length, area, volume and mass.
- Supported area units include m², ft², acres, hectares and the common Nepal land units: ropani, aana, paisa, daam, bigha, kattha and dhur.

### Nepal land-unit factors

The implementation derives square-metre factors from the published square-foot definitions (1 ft = 0.3048 m):

- 1 ropani = 5,476 ft²
- 1 aana = 342.25 ft²
- 1 paisa = 85.5625 ft²
- 1 daam = 21.390625 ft²
- 1 bigha = 72,900 ft²
- 1 kattha = 3,645 ft²
- 1 dhur = 182.25 ft²

These are common conversion references, not a legal cadastral determination. For a valuation, conveyance, or boundary dispute, use the area and unit shown by the relevant Survey Office/Land Revenue record and obtain a formal survey where required.

## Important calculation assumptions

- Brick count defaults to a 10 mm mortar joint and 5% waste; the result rounds up to a whole brick. Override both values when project specifications differ.
- Steel bar weight uses the common estimating approximation d²/162, with bar diameter in millimetres and bar length in metres. Use the approved bar-bending schedule and manufacturer data for final procurement.
- Paint coverage is user-supplied in m²/L. Actual consumption depends on substrate, primer, texture, application method and manufacturer specification.
- Openings are deducted geometrically when the caller supplies `opening_area`. The engine does not infer openings from drawings.
- No automatic allowances are added for laps, cutting, bulking, shrinkage, compaction, wastage (except where explicitly stated), or reinforcement.
- The engine returns geometric quantities. It does not silently apply every Bill of Quantities rule.

## Measurement-standard context

RICS NRM 2 provides detailed measurement rules for building works and distinguishes work sections, descriptions, units and measurement conditions. Its in-situ concrete section states that concrete is measured net and sets specific rules for deductions (including treatment of reinforcement and small voids). Those rules are not universal defaults for every country or contract, so the API deliberately returns transparent geometric quantities rather than pretending to issue a compliant BOQ.

References:
- RICS, *NRM 2: Detailed measurement for building works*, 2nd edition (October 2021): https://www.rics.org/content/dam/ricsglobal/documents/standards/october_2021_nrm_2.pdf
- RICS NRM 2 concrete work-section extract: https://edshare.gcu.ac.uk/3911/2/pdf_download/NRM_2_Sec11.pdf
- Engineering Nepal, *Land Measurement in Nepal: Ropani, Aana, Bigha, Kattha to m²*: https://engineeringnepal.com.np/2019/01/land-measurement-system-in-nepal.html

## API examples

Preview a concrete slab (all dimensions in metres):

```json
{
  "calculation_type": "concrete_volume",
  "dimension_unit": "m",
  "dimensions": {"length": 8, "width": 6, "depth": 0.15}
}
```

Convert Nepal land area:

```json
{
  "value": 1,
  "from_unit": "ropani",
  "to_unit": "m2",
  "dimension": "area"
}
```

Calculate a wall's net plaster area on both faces:

```json
{
  "calculation_type": "plaster_area",
  "dimension_unit": "m",
  "dimensions": {"length": 5, "height": 3, "opening_area": 2, "faces": 2}
}
```
