from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfgen import canvas


def render_certificate_pdf(certificate) -> bytes:
    """Generate a clean CareerHub course completion certificate PDF."""
    buffer = BytesIO()
    width, height = landscape(A4)
    pdf = canvas.Canvas(buffer, pagesize=landscape(A4))

    # Border & subtle background frame
    pdf.setFillColor(colors.HexColor("#F8FAFC"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    pdf.setStrokeColor(colors.HexColor("#4F46E5"))
    pdf.setLineWidth(4)
    pdf.rect(28, 28, width - 56, height - 56, fill=0, stroke=1)

    pdf.setStrokeColor(colors.HexColor("#7C3AED"))
    pdf.setLineWidth(1)
    pdf.rect(38, 38, width - 76, height - 76, fill=0, stroke=1)

    # Header
    pdf.setFillColor(colors.HexColor("#4F46E5"))
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawCentredString(width / 2, height - 90, "CAREERHUB LEARNING ACADEMY")

    pdf.setFillColor(colors.HexColor("#101828"))
    pdf.setFont("Helvetica-Bold", 34)
    pdf.drawCentredString(width / 2, height - 145, "Certificate of Completion")

    pdf.setFillColor(colors.HexColor("#64748B"))
    pdf.setFont("Helvetica", 14)
    pdf.drawCentredString(width / 2, height - 185, "This certifies that")

    recipient_name = certificate.user.full_name or certificate.user.email
    pdf.setFillColor(colors.HexColor("#101828"))
    pdf.setFont("Helvetica-Bold", 28)
    pdf.drawCentredString(width / 2, height - 230, recipient_name)

    pdf.setFillColor(colors.HexColor("#64748B"))
    pdf.setFont("Helvetica", 14)
    pdf.drawCentredString(width / 2, height - 270, "has successfully completed the course")

    pdf.setFillColor(colors.HexColor("#4F46E5"))
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawCentredString(width / 2, height - 310, certificate.course.title)

    pdf.setFillColor(colors.HexColor("#64748B"))
    pdf.setFont("Helvetica", 12)
    pdf.drawCentredString(
        width / 2,
        height - 345,
        f"Instructor: {certificate.course.instructor_name}  |  Difficulty: {certificate.course.difficulty.title()}",
    )

    # Footer metadata
    issued_str = certificate.issued_at.strftime("%d %B %Y")
    pdf.setFillColor(colors.HexColor("#101828"))
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(75, 85, f"Issued: {issued_str}")
    pdf.drawRightString(width - 75, 85, f"Credential ID: {certificate.certificate_code}")

    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
