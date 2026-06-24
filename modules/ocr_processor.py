import pytesseract
from PIL import Image


def extract_text_from_image(image_path):

    try:
        image = Image.open(image_path)

        text = pytesseract.image_to_string(image)

        return text.strip()

    except pytesseract.TesseractNotFoundError:
        return (
            "Tesseract OCR is not installed. "
            "Install it with: brew install tesseract"
        )

    except Exception as e:
        print(f"OCR Error: {e}")
        return ""
