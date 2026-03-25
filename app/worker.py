import os
import base64
import io
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.style import WD_STYLE_TYPE
from app.services.pdf_service import extract_structured, extract_text_parallel  # Keep old for compat

job_status = {}

def process_pdf_job(job_id, pdf_path, output_path):
    try:
        job_status[job_id] = "processing"

        # Use structured extraction
        elements = extract_structured(pdf_path)

        doc = Document()

        for elem in elements:
            elem_type = elem['type']
            page_num = elem.get('page', 0)

            if elem_type == 'paragraph':
                paragraph = doc.add_paragraph(elem['text'])
                style = elem.get('style', {})
                if style:
                    run = paragraph.runs[0]
                    size = style.get('size')
                    if size:
                        run.font.size = Pt(size)
                    # Add more styles if detected (bold etc. in future)

            elif elem_type == 'table':
                rows = elem.get('rows', [])
                if rows and len(rows) > 0:
                    num_rows = len(rows)
                    num_cols = len(rows[0])
                    table = doc.add_table(rows=num_rows, cols=num_cols)
                    table.style = 'Table Grid'
                    for row_idx, row in enumerate(rows):
                        for col_idx, cell_text in enumerate(row):
                            cell = table.cell(row_idx, col_idx)
                            cell.text = str(cell_text or '')

            elif elem_type == 'image':
                try:
                    img_base64 = elem['base64']
                    img_data = base64.b64decode(img_base64)
                    bbox = elem.get('bbox', (0, 0, 100, 100))
                    width_px = bbox[2] - bbox[0]
                    width_inches = Inches(width_px / 72)  # PDF points to inches approx
                    run = doc.add_paragraph().add_run()
                    run.add_picture(io.BytesIO(img_data), width=width_inches)
                except Exception as img_e:
                    print(f"Failed to add image: {img_e}")

        doc.save(output_path)
        job_status[job_id] = "completed"

    except Exception as e:
        job_status[job_id] = f"failed: {str(e)}"
        print(f"Job {job_id} failed: {e}")

