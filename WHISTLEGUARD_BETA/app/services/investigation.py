import re
from datetime import datetime
from sqlalchemy.orm import Session
from ..models import Case, Claim, Analysis, TimelineEvent

PII_PATTERNS = [
    ("PHONE", r"\b(?:\+91[- ]?)?[6-9]\d{9}\b"),
    ("EMAIL", r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    ("EMPLOYEE ID", r"\b(?:EMP|EID|ID)[- ]?\d{3,}\b"),
]

def redact_pii(text: str):
    found, redacted = [], text
    for label, pattern in PII_PATTERNS:
        matches = re.findall(pattern, redacted, flags=re.I)
        if matches:
            found.extend([label] * len(matches))
            redacted = re.sub(pattern, f"[{label} REDACTED]", redacted, flags=re.I)
    def repl(m):
        found.append("NAME")
        return "I am [NAME REDACTED]"
    redacted = re.sub(r"\bI am ([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})", repl, redacted)
    return redacted, found

def extract_claims(text: str):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    claims = [s for s in sentences[:8] if len(s) > 15]
    return claims or ["The submitted complaint requires investigation."]

def run_investigation(db: Session, case: Case):
    for old in list(case.claims): db.delete(old)
    for old in list(case.analyses): db.delete(old)
    for old in list(case.events): db.delete(old)
    db.flush()

    for text in extract_claims(case.complaint.redacted_text):
        db.add(Claim(case_id=case.id, text=text, claim_type="Reported allegation", status="Unverified", confidence=0.50))

    for ev in case.evidence:
        summary = " ".join(ev.extracted_text.strip().split())[:220] if ev.extracted_text else "No machine-readable text extracted."
        db.add(TimelineEvent(case_id=case.id, event_date="Submitted", description=f"{ev.filename}: {summary}", source=ev.filename))

    count = len(case.evidence)
    machine_readable = sum(bool(e.extracted_text.strip()) and e.media_type != "image" for e in case.evidence)

    if count == 0:
        conclusion = "Unverified"
        rationale = "No supporting media was submitted, so the allegation cannot be substantiated from evidence."
        confidence = 0.35
    elif machine_readable:
        conclusion = "Partially substantiated"
        rationale = f"{count} evidence item(s) were received. Machine-readable content was extracted and prepared for claim-to-evidence comparison. Image evidence remains explicitly marked for visual analysis."
        confidence = 0.78
    else:
        conclusion = "Evidence requires visual analysis"
        rationale = f"{count} image evidence item(s) were received. The current local pipeline has preserved them and identified them as visual evidence; a vision-capable model should interpret the actual pixels before a factual conclusion is made."
        confidence = 0.55

    db.add(Analysis(case_id=case.id, category="AI CASE CONCLUSION", result=f"{conclusion}\n\n{rationale}", confidence=confidence))
    if count == 0:
        db.add(Analysis(case_id=case.id, category="EVIDENCE GAP", result="No supporting media available.", confidence=0.90))
    elif not machine_readable:
        db.add(Analysis(case_id=case.id, category="MEDIA VALIDATION", result="Visual evidence identified. Pixel-level interpretation is required before treating visual content as a factual finding.", confidence=0.85))
    case.status = "AI Analysis Complete"
    case.updated_at = datetime.utcnow()
    db.commit()
