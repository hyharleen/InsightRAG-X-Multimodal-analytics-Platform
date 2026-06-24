from modules.ocr_processor import (
    extract_text_from_image
)

def process_image(image_path):

    text = extract_text_from_image(
        image_path
    )

    return text