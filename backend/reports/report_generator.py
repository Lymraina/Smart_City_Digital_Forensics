from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

import os


def generate_report(incident):

    os.makedirs("reports", exist_ok=True)

    filename = f"reports/{incident['case_id']}.pdf"

    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(filename)

    story = []

    story.append(Paragraph("<b>SMART CITY DIGITAL FORENSICS REPORT</b>", styles["Title"]))
    story.append(Paragraph("<br/><br/>", styles["Normal"]))

    story.append(Paragraph(f"<b>Case ID:</b> {incident['case_id']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Device:</b> {incident['device_id']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Attack:</b> {incident['attack_type']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Confidence:</b> {incident['confidence']}%", styles["Normal"]))
    story.append(Paragraph(f"<b>Severity:</b> {incident['severity']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Status:</b> {incident['status']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Recommendation:</b> {incident['recommendation']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Timestamp:</b> {incident['timestamp']}", styles["Normal"]))
    story.append(Paragraph(f"<b>Blockchain Hash:</b> {incident['block_hash']}", styles["Normal"]))

    doc.build(story)

    return filename