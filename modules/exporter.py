"""
modules/exporter.py

Output Export Module
─────────────────────
Handles exporting MCQs to PDF and Word (.docx) formats.
Uses ReportLab for PDF and python-docx for Word export.
"""

import os
import tempfile
from datetime import datetime


def export_to_pdf(mcqs: list, title: str = "MCQ Assessment") -> str:
    """
    Export MCQs to a PDF file using ReportLab.
    
    Args:
        mcqs: List of validated MCQ dicts
        title: Document title
    
    Returns:
        Path to the generated PDF file
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    # ── Create temp file ───────────────────────────────────────────────────────
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
    tmp.close()

    doc = SimpleDocTemplate(
        tmp.name,
        pagesize=A4,
        rightMargin=inch * 0.8,
        leftMargin=inch * 0.8,
        topMargin=inch * 0.8,
        bottomMargin=inch * 0.8
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=20,
        textColor=colors.HexColor('#1a1a2e'),
        spaceAfter=6,
        alignment=TA_CENTER
    )
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=20,
        alignment=TA_CENTER
    )
    question_style = ParagraphStyle(
        'Question',
        parent=styles['Normal'],
        fontSize=11,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#1a1a2e'),
        spaceBefore=12,
        spaceAfter=4
    )
    option_style = ParagraphStyle(
        'Option',
        parent=styles['Normal'],
        fontSize=10,
        leftIndent=20,
        spaceAfter=2
    )
    answer_style = ParagraphStyle(
        'Answer',
        parent=styles['Normal'],
        fontSize=10,
        leftIndent=20,
        textColor=colors.HexColor('#0d6efd'),
        fontName='Helvetica-Bold',
        spaceBefore=4
    )
    explain_style = ParagraphStyle(
        'Explain',
        parent=styles['Normal'],
        fontSize=9,
        leftIndent=20,
        textColor=colors.grey,
        spaceAfter=8
    )

    # ── Build content ──────────────────────────────────────────────────────────
    story = []

    story.append(Paragraph(title, title_style))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y')} | Total Questions: {len(mcqs)}",
        subtitle_style
    ))
    story.append(Spacer(1, 0.2 * inch))

    for i, mcq in enumerate(mcqs, 1):
        story.append(Paragraph(f"Q{i}. {mcq['question']}", question_style))

        option_labels = {'a': 'A', 'b': 'B', 'c': 'C', 'd': 'D'}
        for key in ['a', 'b', 'c', 'd']:
            label = option_labels[key]
            text  = mcq['options'].get(key, '')
            story.append(Paragraph(f"({label})  {text}", option_style))

        correct_letter = mcq['correct_answer'].upper()
        correct_text   = mcq['options'].get(mcq['correct_answer'], '')
        story.append(Paragraph(
            f"✓ Correct Answer: ({correct_letter}) {correct_text}",
            answer_style
        ))

        if mcq.get('explanation'):
            story.append(Paragraph(
                f"Explanation: {mcq['explanation']}",
                explain_style
            ))

    doc.build(story)
    return tmp.name


def export_to_word(mcqs: list, title: str = "MCQ Assessment") -> str:
    """
    Export MCQs to a Word (.docx) file using python-docx.
    
    Args:
        mcqs: List of validated MCQ dicts
        title: Document title
    
    Returns:
        Path to the generated .docx file
    """
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    # ── Page margins ───────────────────────────────────────────────────────────
    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1.2)
        section.right_margin  = Inches(1.2)

    # ── Title ──────────────────────────────────────────────────────────────────
    heading = doc.add_heading(title, level=0)
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    heading.runs[0].font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)

    meta = doc.add_paragraph(
        f"Generated: {datetime.now().strftime('%B %d, %Y')}  |  Questions: {len(mcqs)}"
    )
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.runs[0].font.size = Pt(10)
    meta.runs[0].font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    doc.add_paragraph()  # Spacer

    # ── MCQs ───────────────────────────────────────────────────────────────────
    for i, mcq in enumerate(mcqs, 1):
        # Question
        q_para = doc.add_paragraph()
        q_run  = q_para.add_run(f"Q{i}. {mcq['question']}")
        q_run.bold = True
        q_run.font.size = Pt(11)
        q_run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)
        q_para.space_before = Pt(12)

        # Options
        option_labels = {'a': 'A', 'b': 'B', 'c': 'C', 'd': 'D'}
        for key in ['a', 'b', 'c', 'd']:
            label = option_labels[key]
            text  = mcq['options'].get(key, '')
            opt_para = doc.add_paragraph(style='List Continue')
            opt_para.paragraph_format.left_indent = Inches(0.3)
            opt_run = opt_para.add_run(f"({label})  {text}")
            opt_run.font.size = Pt(10.5)

        # Correct answer
        ans_para = doc.add_paragraph()
        ans_para.paragraph_format.left_indent = Inches(0.3)
        ans_run = ans_para.add_run(
            f"✓ Answer: ({mcq['correct_answer'].upper()}) "
            f"{mcq['options'].get(mcq['correct_answer'], '')}"
        )
        ans_run.bold = True
        ans_run.font.size = Pt(10)
        ans_run.font.color.rgb = RGBColor(0x0d, 0x6e, 0xfd)

        # Explanation
        if mcq.get('explanation'):
            exp_para = doc.add_paragraph()
            exp_para.paragraph_format.left_indent = Inches(0.3)
            exp_run = exp_para.add_run(f"Explanation: {mcq['explanation']}")
            exp_run.font.size = Pt(9.5)
            exp_run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)

    # ── Save ───────────────────────────────────────────────────────────────────
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.docx')
    tmp.close()
    doc.save(tmp.name)
    return tmp.name
