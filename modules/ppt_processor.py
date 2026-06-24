from pptx import Presentation


def extract_ppt_text(ppt_path):

    text = ""

    try:

        prs = Presentation(ppt_path)

        for slide in prs.slides:

            for shape in slide.shapes:

                if hasattr(shape, "text") and shape.text.strip():
                    text += shape.text + "\n"

    except Exception as e:
        print(e)

    return text
