import easyocr
import os

reader = easyocr.Reader(['en'], gpu=False)

def extract_text_from_image(image_path: str) -> str:
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")
    results = reader.readtext(image_path, detail=0)
    return " ".join(results)
