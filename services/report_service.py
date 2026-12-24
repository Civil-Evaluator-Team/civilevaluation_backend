from datetime import datetime, timezone
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_property_report(*, report_number, organization, project, property_record, buildings, inspections, measurements, valuation):
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], fontSize=18, leading=23, textColor=colors.HexColor("#173B5A"), alignment=TA_CENTER, spaceAfter=8))
    styles.add(ParagraphStyle(name="SectionHeading", parent=styles["Heading2"], fontSize=12, textColor=colors.HexColor("#244F70"), spaceBefore=12, spaceAfter=6))
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11, textColor=colors.HexColor("#667788")))
    story = [
        Paragraph("CIVIL EVALUATOR", styles["ReportTitle"]),
        Paragraph("PROPERTY EVALUATION REPORT", styles["Heading2"]),
        Paragraph(f"Report No: {report_number} &nbsp;&nbsp; | &nbsp;&nbsp; Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", styles["SmallNote"]),
        Spacer(1, 8),
        Paragraph("Organization", styles["SectionHeading"]),
        Paragraph(f"{organization.name}", styles["BodyText"]),
        Paragraph("Project", styles["SectionHeading"]),
        Paragraph(project.name if project else "Not linked", styles["BodyText"]),
        Paragraph("Property & Land Details", styles["SectionHeading"]),
    ]
    location = property_record.location
    address_parts = [property_record.address]
    if location:
        address_parts.extend([location.tole, location.ward and f"Ward {location.ward}", location.municipality, location.district, location.province])
    address = ", ".join(part for part in address_parts if part)
    property_rows = [
        ["Property", property_record.name],
        ["Property Code", property_record.property_code or "—"],
        ["Type / Use", f"{property_record.property_type} / {property_record.land_use or '—'}"],
        ["Ownership", property_record.ownership_status or "—"],
        ["Land Area", f"{property_record.area or '—'} {property_record.area_unit or ''}"],
        ["Address", address or "—"],
        ["Parcel / Kitta No.", location.parcel_number if location and location.parcel_number else "—"],
        ["GPS", f"{location.latitude}, {location.longitude}" if location and location.latitude and location.longitude else "—"],
    ]
    story.append(_table(property_rows))
    story.append(Paragraph("Building Information", styles["SectionHeading"]))
    building_rows = [["Building", "Type", "Year", "Structure", "Floors"]]
    for building in buildings:
        floor_count = len(building.floors)
        building_rows.append([building.name, building.building_type or "—", str(building.construction_year or "—"), building.structure_type or "—", str(floor_count)])
    if len(building_rows) == 1:
        building_rows.append(["No building records", "—", "—", "—", "—"])
    story.append(_table(building_rows, header=True))
    story.append(Paragraph("Valuation Summary", styles["SectionHeading"]))
    if valuation:
        story.append(_table([
            ["Valuation Date", str(valuation.valuation_date)],
            ["Method", valuation.method],
            ["Land Value", f"{valuation.land_value:,.2f} {valuation.currency}"],
            ["Building Value", f"{valuation.building_value:,.2f} {valuation.currency}"],
            ["Total Estimated Value", f"{valuation.total_value:,.2f} {valuation.currency}"],
            ["Status", valuation.status],
        ]))
    else:
        story.append(Paragraph("No valuation record was linked to this report.", styles["BodyText"]))
    story.append(Paragraph("Inspection Summary", styles["SectionHeading"]))
    inspection_rows = [["Date", "Status", "Condition", "Summary"]]
    for inspection in inspections:
        inspection_rows.append([str(inspection.inspection_date), inspection.status, inspection.overall_condition or "—", (inspection.summary or "—")[:100]])
    if len(inspection_rows) == 1:
        inspection_rows.append(["—", "No inspections", "—", "—"])
    story.append(_table(inspection_rows, header=True))
    story.append(Paragraph("Measurement Records", styles["SectionHeading"]))
    measurement_rows = [["Title", "Calculation", "Result", "Unit"]]
    for measurement in measurements:
        measurement_rows.append([measurement.title, measurement.calculation_type.replace("_", " "), str(measurement.result), measurement.unit])
    if len(measurement_rows) == 1:
        measurement_rows.append(["—", "No measurements", "—", "—"])
    story.append(_table(measurement_rows, header=True))
    story.extend([Spacer(1, 14), Paragraph("This document is generated from records entered in Civil Evaluator. Verify source documents, measurements, applicable rates, assumptions and professional conclusions before signing or issuing this report.", styles["SmallNote"])])
    document.build(story)
    return buffer.getvalue()


def _table(rows, header=False):
    table = Table(rows, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9E1E8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.extend([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF1F6")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")])
    else:
        commands.extend([("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F4F7F9")), ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold")])
    table.setStyle(TableStyle(commands))
    return table