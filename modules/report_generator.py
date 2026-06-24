import os
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


def generate_pdf_report(
    question,
    answer,
    confidence,
    verification,
    reliability,
    query_type,
    output_file
):

    os.makedirs(
        os.path.dirname(output_file) if os.path.dirname(output_file) else ".",
        exist_ok=True
    )

    doc = SimpleDocTemplate(output_file, pagesize=A4)

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            "InsightRAG-X Report",
            styles["Title"]
        )
    )

    content.append(
        Spacer(1, 20)
    )

    content.append(
        Paragraph(
            f"<b>Question:</b> {question}",
            styles["BodyText"]
        )
    )

    content.append(
        Spacer(1, 10)
    )

    content.append(
        Paragraph(
            f"<b>Answer:</b> {answer}",
            styles["BodyText"]
        )
    )

    content.append(
        Spacer(1, 10)
    )

    content.append(
        Paragraph(
            f"<b>Confidence:</b> {confidence}%",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Verification:</b> {verification}",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Reliability:</b> {reliability}",
            styles["BodyText"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Query Type:</b> {query_type}",
            styles["BodyText"]
        )
    )

    doc.build(content)

    return output_file
