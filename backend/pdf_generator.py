"""
PDF report generation for GPU soundcheck analysis.

Creates downloadable PDF reports suitable for warranty claims or support tickets.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from io import BytesIO
from datetime import datetime

from models import AnalysisReport
from schemas import AudioFeatures
import json


def generate_pdf_report(report: AnalysisReport) -> BytesIO:
    """
    Generate a PDF report from an AnalysisReport database model.

    Creates a professional-looking PDF document with:
    - Header with app name and timestamp
    - Summary diagnosis
    - Risk level and confidence
    - Technical details
    - Warranty report text
    - Audio features breakdown

    Args:
        report: AnalysisReport ORM model instance

    Returns:
        BytesIO: PDF file buffer ready to send as response
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch)

    # Container for PDF elements
    story = []

    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=12,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=6,
        spaceBefore=12
    )
    body_style = styles['BodyText']
    small_style = ParagraphStyle(
        'Small',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#7f8c8d')
    )

    # --- Header ---
    story.append(Paragraph("AI Soundcheck for Your GPU", title_style))
    story.append(Paragraph(
        f"Analysis Report · Generated {report.created_at.strftime('%B %d, %Y at %I:%M %p UTC')}",
        small_style
    ))
    story.append(Spacer(1, 0.3 * inch))

    # --- Report ID ---
    story.append(Paragraph(f"<b>Report ID:</b> {report.id}", body_style))
    story.append(Spacer(1, 0.2 * inch))

    # --- Risk Level Badge ---
    risk_colors = {
        "likely_harmless": colors.HexColor('#27ae60'),
        "monitor": colors.HexColor('#f39c12'),
        "seek_support": colors.HexColor('#e74c3c')
    }
    risk_labels = {
        "likely_harmless": "Likely Harmless",
        "monitor": "Monitor",
        "seek_support": "Seek Support"
    }

    risk_color = risk_colors.get(report.risk_level, colors.gray)
    risk_label = risk_labels.get(report.risk_level, report.risk_level.upper())

    risk_table = Table(
        [[Paragraph(f"<b>Risk Level: {risk_label}</b>", body_style),
          Paragraph(f"<b>Confidence: {int(report.confidence * 100)}%</b>", body_style)]],
        colWidths=[3 * inch, 2 * inch]
    )
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), risk_color),
        ('BACKGROUND', (1, 0), (1, 0), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (0, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('PADDING', (0, 0), (-1, -1), 12),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7'))
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 0.3 * inch))

    # --- Diagnosis Summary ---
    story.append(Paragraph("Diagnosis Summary", heading_style))
    story.append(Paragraph(report.diagnosis_summary, body_style))
    story.append(Spacer(1, 0.2 * inch))

    # --- Detailed Explanation ---
    story.append(Paragraph("Detailed Explanation", heading_style))
    story.append(Paragraph(report.detailed_explanation, body_style))
    story.append(Spacer(1, 0.2 * inch))

    # --- User Notes (if provided) ---
    if report.user_notes:
        story.append(Paragraph("User Context", heading_style))
        story.append(Paragraph(report.user_notes, body_style))
        story.append(Spacer(1, 0.2 * inch))

    # --- Warranty Report Text ---
    story.append(Paragraph("Warranty/Support Report", heading_style))
    story.append(Paragraph(
        "<i>You can copy the text below for use in support tickets or warranty claims:</i>",
        small_style
    ))
    story.append(Spacer(1, 0.1 * inch))

    warranty_box = Table(
        [[Paragraph(report.warranty_report_text, body_style)]],
        colWidths=[6 * inch]
    )
    warranty_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
        ('PADDING', (0, 0), (-1, -1), 12)
    ]))
    story.append(warranty_box)
    story.append(Spacer(1, 0.3 * inch))

    # --- Technical Features ---
    story.append(Paragraph("Technical Audio Analysis", heading_style))

    try:
        features = AudioFeatures(**json.loads(report.features_json))

        features_data = [
            ["Metric", "Value"],
            ["Duration", f"{features.duration_seconds:.1f} seconds"],
            ["Average Loudness", f"{features.avg_loudness_db:.1f} dBFS"],
            ["Low Frequency Energy (0-500 Hz)", f"{features.spectral_profile.low_band_energy * 100:.1f}%"],
            ["Mid Frequency Energy (500-2000 Hz)", f"{features.spectral_profile.mid_band_energy * 100:.1f}%"],
            ["High Frequency Energy (2-20 kHz)", f"{features.spectral_profile.high_band_energy * 100:.1f}%"],
            ["Dominant Frequency", f"{features.spectral_profile.dominant_frequency_hz:.0f} Hz"],
            ["Narrowband Tone Likelihood", f"{features.spectral_profile.narrowband_tone_likelihood * 100:.0f}%"],
            ["Loudness Variance", f"{features.temporal_profile.loudness_variance:.3f}"],
            ["Acoustic Spikes Detected", f"{features.temporal_profile.num_spikes}"]
        ]

        features_table = Table(features_data, colWidths=[3.5 * inch, 2.5 * inch])
        features_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        story.append(features_table)

    except Exception as e:
        story.append(Paragraph(f"<i>Could not parse technical features: {str(e)}</i>", small_style))

    story.append(Spacer(1, 0.4 * inch))

    # --- Disclaimer ---
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#7f8c8d'),
        borderColor=colors.HexColor('#e74c3c'),
        borderWidth=1,
        borderPadding=10,
        backColor=colors.HexColor('#fef5e7')
    )
    story.append(Paragraph(
        "<b>Disclaimer:</b> This tool provides informational analysis only and is not a hardware diagnostic "
        "or safety guarantee. Always consult your GPU manufacturer or a professional technician for "
        "definitive assessment.",
        disclaimer_style
    ))

    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer
