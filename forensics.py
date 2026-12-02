from pathlib import Path
import io
from PIL import Image, ImageChops
import numpy as np
import cv2
import pytesseract

def _load(path):
    if path.suffix.lower() == ".pdf":
        try:
            import fitz
            doc = fitz.open(str(path))
            page = doc[0]
            pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
            return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB"), "PDF first page rendered"
        except Exception as e:
            return None, f"PDF rendering unavailable: {e}"
    return Image.open(path).convert("RGB"), "Image loaded"

def _ocr(img):
    try:
        text = pytesseract.image_to_string(img)
        return {"available": True, "text": text[:5000], "characters": len(text.strip())}
    except Exception as e:
        return {"available": False, "text": "", "characters": 0, "error": str(e)}

def _ela(img):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    recompressed = Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    diff = ImageChops.difference(img, recompressed)
    return round(float(np.asarray(diff).astype(np.float32).mean()), 3)

def analyze_document(path: Path, original_name: str):
    img, note = _load(path)
    if img is None:
        return {"filename": original_name, "status": "Needs Review", "risk_score": 40,
                "evidence": [note], "ocr": {"available": False, "text": ""},
                "limitations": ["Use JPG/PNG if PDF rendering is unavailable."]}

    gray = np.asarray(img.convert("L"))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    edges = cv2.Canny(gray, 100, 200)
    edge_density = float((edges > 0).mean())
    ela = _ela(img)
    ocr = _ocr(img)

    score = 0
    evidence = []
    if ela > 8:
        score += 25
        evidence.append("Elevated JPEG recompression difference (ELA).")
    elif ela > 4:
        score += 12
        evidence.append("Moderate JPEG recompression difference (ELA).")
    if sharpness < 60:
        score += 8
        evidence.append("Low image sharpness detected.")
    if edge_density < 0.015:
        score += 6
        evidence.append("Low edge density detected.")
    if ocr["available"] and ocr["characters"] < 30:
        score += 7
        evidence.append("Very little OCR text was recovered.")

    score = min(100, score)
    status = "Suspicious" if score >= 60 else ("Needs Review" if score >= 30 else "No strong tampering signal")

    return {
        "filename": original_name, "status": status, "risk_score": score,
        "evidence": evidence or ["No strong signal was detected by the current prototype checks."],
        "ocr": ocr,
        "image": {"width": img.width, "height": img.height,
                  "ela_mean_difference": ela, "sharpness_variance": round(sharpness, 2),
                  "edge_density": round(edge_density, 4)},
        "limitations": [
            "This is a screening prototype, not a legal authenticity certificate.",
            "ELA and visual heuristics can create false positives and false negatives.",
            "Institution/database verification is not included."
        ]
    }
