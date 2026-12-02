from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from pathlib import Path
import tempfile, shutil
from .forensics import analyze_document

app = FastAPI(title="AI Document Forensics", version="1.0.0")
ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"

@app.get("/", response_class=HTMLResponse)
def home():
    return (STATIC / "index.html").read_text(encoding="utf-8")

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".pdf"}:
        return JSONResponse({"error": "Only JPG, JPEG, PNG and PDF files are supported."}, status_code=400)
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        shutil.copyfileobj(file.file, tmp)
        path = Path(tmp.name)
    try:
        return analyze_document(path, file.filename or "document")
    finally:
        path.unlink(missing_ok=True)
