"""
app.py
CorpValet Client Intake — FastAPI application.

Flow:
  GET  /            -> intake form
  POST /submit       -> validate -> save to SQLite -> generate .docx -> send/simulate email -> confirmation page
  GET  /admin         -> dashboard listing every submission
  GET  /download/{id} -> download the generated confirmation document for a submission
"""

from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from database import init_db, insert_submission, get_all_submissions, get_submission, update_email_status
from doc_generator import generate_intake_document
from email_service import send_confirmation_email
from validators import validate_submission

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="CorpValet Client Intake")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

ENTITY_TYPES = ["LLC", "Corporation"]


@app.on_event("startup")
def _startup() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"errors": {}, "values": {}, "entity_types": ENTITY_TYPES},
    )


@app.post("/submit", response_class=HTMLResponse)
async def submit(
    request: Request,
    full_name: str = Form(""),
    email: str = Form(""),
    business_name: str = Form(""),
    entity_type: str = Form(""),
    state_of_formation: str = Form(""),
    registered_agent_required: str = Form(""),
):
    form_data = {
        "full_name": full_name,
        "email": email,
        "business_name": business_name,
        "entity_type": entity_type,
        "state_of_formation": state_of_formation,
        "registered_agent_required": registered_agent_required,
    }

    errors = validate_submission(form_data)
    if errors:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "errors": errors,
                "values": form_data,
                "entity_types": ENTITY_TYPES,
            },
            status_code=422,
        )

    clean_data = {k: v.strip() for k, v in form_data.items()}

    submission_id, submitted_at = insert_submission(clean_data)
    doc_path = generate_intake_document(submission_id, clean_data, submitted_at)
    email_result = send_confirmation_email(clean_data, submission_id, doc_path)
    update_email_status(
        submission_id, "sent" if email_result["sent"] else "simulated"
    )

    return templates.TemplateResponse(
        request,
        "success.html",
        {
            "data": clean_data,
            "submission_id": submission_id,
            "submitted_at": submitted_at,
            "doc_filename": doc_path.name,
            "email_result": email_result,
        },
    )


@app.get("/download/{submission_id}")
async def download_doc(submission_id: int):
    row = get_submission(submission_id)
    if not row:
        raise HTTPException(status_code=404, detail="Submission not found.")

    doc_path = BASE_DIR / "generated_docs" / f"intake_{submission_id}.docx"
    if not doc_path.exists():
        raise HTTPException(status_code=404, detail="Document not found.")

    return FileResponse(
        path=doc_path,
        filename=doc_path.name,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@app.get("/admin", response_class=HTMLResponse)
async def admin(request: Request):
    submissions = get_all_submissions()
    return templates.TemplateResponse(
        request,
        "admin.html",
        {"submissions": submissions},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
