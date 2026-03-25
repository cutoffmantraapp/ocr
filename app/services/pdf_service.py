import fitz
import pytesseract
from PIL import Image
import io
from concurrent.futures import ThreadPoolExecutor
from app.utils.image_utils import preprocess_image
import pdfplumber # pyright: ignore[reportMissingImports]
from typing import List, Dict, Any
import base64

def process_ocr_page(page):
    text = page.get_text("text")

    # If low text → OCR
    if not text.strip() or len(text.strip()) < 50:
        pix = page.get_pixmap(dpi=300)
        img = Image.open(io.BytesIO(pix.tobytes()))
        img = preprocess_image(img)

        text = pytesseract.image_to_string(
            img,
            config="--oem 3 --psm 6"
        )

    return text


def extract_text_parallel(pdf_path):
    doc = fitz.open(pdf_path)

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(process_ocr_page, doc))

    return "\n".join(results)


def extract_page_elements(plumber_page, page_num: int) -> List[Dict[str, Any]]:
    elements: List[Dict[str, Any]] = []
    # Lines/paragraphs
    lines = plumber_page.extract_lines()
    for line in lines:
        elements.append({
            'type': 'paragraph',
            'text': line.get('text', '').strip(),
            'page': page_num,
            'bbox': line.get('bbox', (0,0,0,0))
        })
    # Tables
    tables = plumber_page.extract_tables()
    for table_idx, table in enumerate(tables or []):
        elements.append({
            'type': 'table',
            'page': page_num,
            'table_id': table_idx,
            'rows': [[cell or '' for cell in row] for row in table] if table else []
        })
    # Images
    for img_idx, img_dict in enumerate(plumber_page.images):
        try:
            img_bbox = img_dict['bbox']
            img_crop = plumber_page.crop(img_bbox).to_image(resolution=150)
            img_bytes = img_crop.bytes
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            elements.append({
                'type': 'image',
                'page': page_num,
                'image_id': img_idx,
                'base64': img_base64,
                'bbox': img_bbox
            })
        except Exception as e:
            print(f"Failed to extract image {img_idx}: {e}")
    return elements


def extract_structured(pdf_path: str) -> List[Dict[str, Any]]:
    elements: List[Dict[str, Any]] = []
    doc = None
    try:
        with pdfplumber.open(pdf_path) as pdf_doc:
            for page_num, page in enumerate(pdf_doc.pages):
                page_text = page.extract_text()
                if page_text and len(page_text.strip()) > 50:
                    # Layout-aware
                    page_elements = extract_page_elements(page, page_num)
                    elements.extend(page_elements)
                else:
                    # OCR fallback
                    if doc is None:
                        doc = fitz.open(pdf_path)
                    fitz_page = doc[page_num]
                    ocr_text = process_ocr_page(fitz_page)
                    elements.append({
                        'type': 'paragraph',
                        'text': ocr_text,
                        'page': page_num,
                        'style': {'source': 'ocr'}
                    })
    except Exception as e:
        print(f"Extraction error: {e}, using plain OCR fallback")
        elements = [{'type': 'paragraph', 'text': extract_text_parallel(pdf_path), 'page': 0}]
    finally:
        if doc:
            doc.close()
    return elements

