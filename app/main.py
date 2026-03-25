from fastapi import FastAPI, UploadFile, File, BackgroundTasks
import shutil
import os
import uuid
from app.worker import process_pdf_job, job_status
from fastapi.responses import FileResponse

app = FastAPI()

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.post("/upload-pdf/")
async def upload_pdf(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    job_id = str(uuid.uuid4())

    file_path = os.path.join(UPLOAD_DIR, f"{job_id}.pdf")
    output_path = os.path.join(OUTPUT_DIR, f"{job_id}.docx")

    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Start background job
    background_tasks.add_task(process_pdf_job, job_id, file_path, output_path)

    job_status[job_id] = "queued"

    return {
        "job_id": job_id,
        "status": "queued"
    }


@app.get("/job-status/{job_id}")
def get_status(job_id: str):
    return {
        "job_id": job_id,
        "status": job_status.get(job_id, "not found")
    }


@app.get("/download/{job_id}")
def download_file(job_id: str):
    file_path = os.path.join("outputs", f"{job_id}.docx")

    if not os.path.exists(file_path):
        return {"error": "File not ready"}

    return FileResponse(
        path=file_path,
        filename=f"{job_id}.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )