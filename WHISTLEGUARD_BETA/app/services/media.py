from pathlib import Path
from pypdf import PdfReader
import pandas as pd

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
DATA_EXT = {".csv", ".xlsx"}
DOC_EXT = {".pdf", ".docx", ".txt"}

def classify(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext in IMAGE_EXT: return "image"
    if ext in DATA_EXT: return "data"
    if ext in DOC_EXT: return "document"
    return "unknown"

def extract_media(path: Path, filename: str):
    kind = classify(filename)
    if kind == "image":
        return kind, "Image evidence received. Visual interpretation is required for visible text, objects, screenshots and contextual cues.", 0.70
    if kind == "data":
        try:
            df = pd.read_csv(path) if path.suffix.lower() == ".csv" else pd.read_excel(path)
            sample = df.head(30).to_csv(index=False)
            return kind, f"Structured data detected. Rows: {len(df)}. Columns: {', '.join(map(str, df.columns))}.\nSample:\n{sample}", 0.95
        except Exception as e:
            return kind, f"Structured-data parsing failed: {e}", 0.20
    if path.suffix.lower() == ".pdf":
        try:
            reader = PdfReader(str(path))
            text = "\n".join((p.extract_text() or "") for p in reader.pages)
            return kind, text[:30000], 0.92
        except Exception as e:
            return kind, f"PDF extraction failed: {e}", 0.20
    if path.suffix.lower() == ".docx":
        try:
            from docx import Document
            doc = Document(str(path))
            text = "\n".join(p.text for p in doc.paragraphs)
            return kind, text[:30000], 0.92
        except Exception as e:
            return kind, f"DOCX extraction failed: {e}", 0.20
    try:
        return kind, path.read_text(errors="ignore")[:30000], 0.80
    except Exception:
        return kind, "Unsupported media format.", 0.10
