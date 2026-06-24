from docx import Document


def extract_docx_text(docx_path):

    text = ""

    try:
        doc = Document(docx_path)

        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"

    except Exception as e:
        print(e)

    return text
