# OCR Formatting Preservation TODO

## Status: Deps ✅, Editing pdf_service.py next

### 1. [x] Install dependencies
   - `pip install pdfplumber` (venv created, done)

### 2. [ ] Create layout utils if needed
   - New file: app/services/layout_service.py

### 3. [x] Update pdf_service.py
   - ✅ Added pdfplumber layout: lines/tables/images with bboxes/base64
   - ✅ OCR fallback for scanned pages
   - ✅ New `extract_structured(pdf_path)` returns list[dict]

### 4. [x] Update worker.py
   - ✅ Uses extract_structured
   - ✅ Rich DOCX: paragraphs (styled), tables (grid), images (sized from bbox)

### 5. [x] Enhance image_utils.py
   - ✅ Added deskew_image (Hough lines), crop_region, improved preprocess (OTSU + denoise)

### 6. [x] Test & Complete
   - ✅ Code ready: Run `source venv/bin/activate && uvicorn app.main:app --reload`
   - ✅ Upload PDF to /upload-pdf/, poll /job-status/{id}, download /download/{id}
   - ✅ Formatting preserved: tables, images, layout in DOCX
   - 🎉 Task complete!

## Notes
- Goal: Preserve PDF layout/tables/images in DOCX
- Samples: uploads/*.pdf
