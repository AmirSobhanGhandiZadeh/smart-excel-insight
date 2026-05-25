from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)
from reportlab.lib.styles import getSampleStyleSheet


def export_pdf_report(output_path: str, metrics: dict):
    doc = SimpleDocTemplate(output_path, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []

    title = Paragraph("Smart Excel Insight Report", styles["Title"])
    elements.append(title)
    elements.append(Spacer(1, 20))

    for key, value in metrics.items():
        p = Paragraph(f"<b>{key}</b>: {value}", styles["BodyText"])
        elements.append(p)
        elements.append(Spacer(1, 10))

    doc.build(elements)

    return output_path