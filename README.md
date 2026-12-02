# AI Document Forensics

AI-assisted document/certificate fraud screening prototype.

## Run
python -m venv .venv
Windows: .venv\Scripts\activate
Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

Open http://127.0.0.1:8000

Install Tesseract separately for OCR. The application still runs without OCR.
