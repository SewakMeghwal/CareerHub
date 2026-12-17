from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer


def render_resume_pdf(resume) -> bytes:
    """Render a professional multi-section CareerHub resume PDF using ReportLab."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=36,
        bottomMargin=36,
    )

    accent_hex = resume.template.accent_color if resume.template else "#4F46E5"
    accent = colors.HexColor(accent_hex)
    dark_navy = colors.HexColor("#101828")
    muted = colors.HexColor("#475569")

    styles = getSampleStyleSheet()
    name_style = ParagraphStyle(
        "ResumeName",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        textColor=dark_navy,
        spaceAfter=2,
    )
    headline_style = ParagraphStyle(
        "ResumeHeadline",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        textColor=accent,
        spaceAfter=4,
    )
    meta_style = ParagraphStyle(
        "ResumeMeta",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        textColor=muted,
        spaceAfter=8,
    )
    section_style = ParagraphStyle(
        "SectionTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        textColor=accent,
        spaceBefore=10,
        spaceAfter=4,
    )
    item_title_style = ParagraphStyle(
        "ItemTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=dark_navy,
        spaceAfter=1,
    )
    body_style = ParagraphStyle(
        "BodyTextCH",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=4,
    )

    story = [Paragraph(resume.full_name, name_style)]
    if resume.headline:
        story.append(Paragraph(resume.headline, headline_style))

    contact_parts = [p for p in [resume.email, resume.phone, resume.location] if p]
    links = [p for p in [resume.linkedin_url, resume.github_url, resume.portfolio_url] if p]
    if contact_parts:
        story.append(Paragraph("  |  ".join(contact_parts), meta_style))
    if links:
        story.append(Paragraph("  |  ".join(links), meta_style))

    story.append(HRFlowable(width="100%", thickness=1.2, color=accent, spaceAfter=6))

    if resume.summary:
        story.append(Paragraph("PROFESSIONAL SUMMARY", section_style))
        story.append(Paragraph(resume.summary.replace("\n", "<br/>"), body_style))

    skills = list(resume.skills.all())
    if skills:
        story.append(Paragraph("SKILLS", section_style))
        story.append(Paragraph(", ".join(s.name for s in skills), body_style))

    experiences = list(resume.experiences.all())
    if experiences:
        story.append(Paragraph("EXPERIENCE", section_style))
        for exp in experiences:
            end_str = "Present" if exp.is_current else (exp.end_date or "")
            loc_str = f" — {exp.location}" if exp.location else ""
            story.append(
                Paragraph(
                    f"{exp.job_title} | {exp.company_name}{loc_str} ({exp.start_date} - {end_str})",
                    item_title_style,
                )
            )
            if exp.description:
                story.append(Paragraph(exp.description.replace("\n", "<br/>"), body_style))
            story.append(Spacer(1, 3))

    projects = list(resume.projects.all())
    if projects:
        story.append(Paragraph("PROJECTS", section_style))
        for proj in projects:
            stack = f" [{proj.tech_stack}]" if proj.tech_stack else ""
            story.append(Paragraph(f"{proj.title}{stack}", item_title_style))
            if proj.description:
                story.append(Paragraph(proj.description.replace("\n", "<br/>"), body_style))

    educations = list(resume.educations.all())
    if educations:
        story.append(Paragraph("EDUCATION", section_style))
        for edu in educations:
            grade = f" | {edu.grade}" if edu.grade else ""
            field = f" in {edu.field_of_study}" if edu.field_of_study else ""
            story.append(
                Paragraph(
                    f"{edu.degree}{field} — {edu.institution} ({edu.start_year} - {edu.end_year or 'Present'}){grade}",
                    body_style,
                )
            )

    if resume.certifications:
        story.append(Paragraph("CERTIFICATIONS", section_style))
        for cert in resume.certifications:
            story.append(Paragraph(f"• {cert}", body_style))

    if resume.achievements:
        story.append(Paragraph("ACHIEVEMENTS", section_style))
        for ach in resume.achievements:
            story.append(Paragraph(f"• {ach}", body_style))

    if resume.languages:
        story.append(Paragraph("LANGUAGES", section_style))
        story.append(Paragraph(", ".join(str(lang) for lang in resume.languages), body_style))

    doc.build(story)
    return buffer.getvalue()
