from pathlib import Path
import json
import re
from uuid import uuid4
from fastapi import FastAPI, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from datetime import datetime
from .database import Base, engine, SessionLocal, DB_PATH
from .models import Case, Complaint, Evidence, Message, Analysis, Claim, TimelineEvent, ClaimEvidence, AuditLog
from .services.media import extract_media
from .services.investigation import redact_pii, run_investigation
from .services.security import make_reporter_token, hash_token, verify_token
from .services.integrity import sha256_file
from .services.gemini import run_gemini, ask_gemini
import mimetypes
import sqlite3

BASE = Path(__file__).resolve().parent.parent
UPLOADS = BASE / "uploads"
PROTECTED = BASE / "protected_data"
UPLOADS.mkdir(exist_ok=True)
PROTECTED.mkdir(exist_ok=True)
Base.metadata.create_all(bind=engine)

# Lightweight SQLite migration for an existing local database.
with sqlite3.connect(DB_PATH) as conn:
    cols = {row[1] for row in conn.execute("PRAGMA table_info(cases)").fetchall()}
    if "reporter_token_hash" not in cols:
        conn.execute("ALTER TABLE cases ADD COLUMN reporter_token_hash VARCHAR(128)")
        conn.commit()
    analysis_cols = {row[1] for row in conn.execute("PRAGMA table_info(analyses)").fetchall()}
    if "structured_json" not in analysis_cols:
        conn.execute('ALTER TABLE analyses ADD COLUMN structured_json TEXT DEFAULT ""')
        conn.commit()
    evidence_cols = {row[1] for row in conn.execute("PRAGMA table_info(evidence)").fetchall()}
    if "sha256" not in evidence_cols:
        conn.execute('ALTER TABLE evidence ADD COLUMN sha256 VARCHAR(64) DEFAULT ""')
        conn.commit()


app = FastAPI(title="AI WhistleGuard")
app.mount("/static", StaticFiles(directory=BASE / "app" / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "app" / "templates")
templates.env.filters["from_json"] = json.loads

def next_case_id(db):
    return f"WB-2026-{db.query(Case).count()+1:03d}"

@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse(request=request, name="landing.html", context={})

@app.get("/report", response_class=HTMLResponse)
def report(request: Request):
    return templates.TemplateResponse(request=request, name="report.html", context={})


@app.post("/report")
async def submit_report(
    request: Request,
    complaint: str = Form(...),
    evidence: list[UploadFile] = File(default=[]),
):
    db = SessionLocal()
    try:
        case_id = next_case_id(db)
        reporter_token = make_reporter_token()
        redacted, pii = redact_pii(complaint)

        case = Case(
            case_id=case_id,
            title="Anonymous complaint",
            status="Submitted",
            reporter_token_hash=hash_token(reporter_token),
        )
        db.add(case)
        db.flush()

        db.add(Complaint(
            case_id=case.id,
            original_text=complaint,
            redacted_text=redacted,
            pii_found=", ".join(pii)
        ))

        protected = PROTECTED / f"PII_Protected_data_{case_id}.txt"
        protected.write_text(
            "WHISTLEGUARD — PII PROTECTED DATA\n"
            f"Case: {case_id}\n\n"
            "REDACTED COMPLAINT\n"
            "==================\n"
            f"{redacted}\n\n"
            "PII CATEGORIES DETECTED\n"
            "========================\n"
            f"{', '.join(pii) if pii else 'None detected'}\n",
            encoding="utf-8"
        )

        for upload in evidence:
            if not upload or not upload.filename:
                continue
            safe = Path(upload.filename).name
            stored = UPLOADS / f"{case_id}_{uuid4().hex[:8]}_{safe}"
            stored.write_bytes(await upload.read())
            kind, extracted, confidence = extract_media(stored, safe)
            summary = {
                "image": "Image evidence received; visual interpretation required.",
                "document": "Document content extracted.",
                "data": "Structured data parsed.",
                "unknown": "Unsupported media; manual review required.",
            }[kind]
            db.add(Evidence(
                case_id=case.id,
                filename=safe,
                media_type=kind,
                storage_path=str(stored),
                extracted_text=extracted,
                analysis_summary=summary,
                confidence=confidence,
                sha256=sha256_file(stored)
            ))

        audit(db, case, "CASE CREATED", f"Anonymous report submitted with {len(case.evidence)} evidence item(s).")
        db.commit()
        return templates.TemplateResponse(
            request=request,
            name="submitted.html",
            context={"case_id": case_id, "reporter_token": reporter_token},
        )
    finally:
        db.close()

@app.get("/case/{case_id}", response_class=HTMLResponse)
def case_view(request: Request, case_id: str):
    db = SessionLocal()
    try:
        case = db.query(Case).filter_by(case_id=case_id).first()
        if not case: raise HTTPException(404, "Case not found")
        return templates.TemplateResponse(request=request, name="case.html", context={"case": case})
    finally:
        db.close()

def get_case(db, case_id):
    return db.query(Case).filter(Case.case_id == case_id).first()

def audit(db, case, action, detail=""):
    db.add(AuditLog(case_id=case.id, action=action, detail=detail))


@app.post("/case/{case_id}/analyze")
def analyze_case(case_id: str):
    db = SessionLocal()
    try:
        case = get_case(db, case_id)
        if not case:
            raise HTTPException(404, "Case not found")

        run_investigation(db, case)
        db.refresh(case)

        claims = [
            c.text for c in case.claims
            if c.text and len(c.text.strip()) > 20
            and c.text.strip().lower() not in {"please investigate this.", "please investigate this"}
        ]

        media = []
        for ev in case.evidence:
            mime = mimetypes.guess_type(ev.filename)[0] or "application/octet-stream"
            media.append((ev.storage_path, mime))

        for old in list(case.analyses):
            if old.category == "GEMINI CASE CONCLUSION":
                db.delete(old)
        db.flush()

        result = run_gemini(case.complaint.redacted_text, media, claims)



        if result and not result.get("error"):

            # ---------------------------------------------------------
            # 1. SAVE THE COMPLETE GEMINI INVESTIGATION
            # ---------------------------------------------------------
            db.add(Analysis(
                case_id=case.id,
                category="GEMINI CASE CONCLUSION",
                result=result.get("summary", ""),
                structured_json=json.dumps(result, ensure_ascii=False),
                confidence=result.get("confidence", 0.0)
            ))

            # ---------------------------------------------------------
            # 2. UPDATE CLAIMS FROM GEMINI FINDINGS
            # ---------------------------------------------------------
            findings = result.get("findings", [])

            for finding in findings:
                statement = str(finding.get("statement", "")).strip()
                relation = str(finding.get("relation", "INCONCLUSIVE")).upper().strip()

                if not statement:
                    continue

                # Convert Gemini terminology into our UI terminology
                status_map = {
                    "SUPPORTED": "Supported",
                    "CONTRADICTED": "Contradicted",
                    "INCONCLUSIVE": "Inconclusive",
                }

                new_status = status_map.get(relation, "Inconclusive")

                # Find the claim that this finding refers to.
                # We use word overlap rather than requiring exact text,
                # because Gemini may paraphrase the claim.
                best_claim = None
                best_score = 0

                statement_words = {
                    word.lower().strip(".,!?;:\"'()[]")
                    for word in statement.split()
                    if len(word) > 3
                }

                for claim in case.claims:
                    claim_words = {
                        word.lower().strip(".,!?;:\"'()[]")
                        for word in claim.text.split()
                        if len(word) > 3
                    }

                    if not statement_words or not claim_words:
                        continue

                    overlap = len(statement_words & claim_words)
                    score = overlap / max(1, min(
                        len(statement_words),
                        len(claim_words)
                    ))

                    if score > best_score:
                        best_score = score
                        best_claim = claim

                # Only update when there is reasonable textual overlap.
                if best_claim and best_score >= 0.35:
                    best_claim.status = new_status
                    best_claim.confidence = float(
                        result.get("confidence", 0.0)
                    )

            # ---------------------------------------------------------
            # 3. UPDATE EVIDENCE RECORDS
            # ---------------------------------------------------------
            evidence_summary = result.get("summary", "")

            for ev in case.evidence:

                # Sources Gemini associated with findings
                relevant_findings = []

                for finding in findings:
                    sources = finding.get("sources", []) or []

                    if ev.filename in sources:
                        relevant_findings.append(finding)

                if relevant_findings:
                    lines = [
                        "AI visual/document analysis complete.",
                        ""
                    ]

                    for finding in relevant_findings:
                        relation = finding.get(
                            "relation",
                            "INCONCLUSIVE"
                        )

                        statement = finding.get(
                            "statement",
                            ""
                        )

                        lines.append(
                            f"{relation}: {statement}"
                        )

                    ev.analysis_summary = "\n".join(lines)

                else:
                    ev.analysis_summary = (
                        "AI analysis complete. "
                        + evidence_summary
                    )

                ev.confidence = float(
                    result.get("confidence", 0.0)
                )

            # ---------------------------------------------------------
            # 4. SAVE EVIDENCE GAPS
            # ---------------------------------------------------------
            for gap in result.get("evidence_gaps", []):

                if isinstance(gap, dict):
                    statement = gap.get(
                        "statement",
                        "Evidence gap identified."
                    )
                    sources = gap.get("sources", [])
                else:
                    statement = str(gap)
                    sources = []

                db.add(Analysis(
                    case_id=case.id,
                    category="EVIDENCE GAP",
                    result=statement,
                    structured_json=json.dumps(
                        {
                            "statement": statement,
                            "sources": sources
                        },
                        ensure_ascii=False
                    ),
                    confidence=0.0
                ))

            # ---------------------------------------------------------
            # 5. SAVE NEXT VERIFICATION STEPS
            # ---------------------------------------------------------
            for step in result.get("next_steps", []):

                db.add(Analysis(
                    case_id=case.id,
                    category="NEXT VERIFICATION",
                    result=str(step),
                    structured_json=json.dumps(
                        {"step": str(step)},
                        ensure_ascii=False
                    ),
                    confidence=0.0
                ))

            # ---------------------------------------------------------
            # 6. UPDATE CASE STATUS
            # ---------------------------------------------------------
            case.status = "Gemini Investigation Complete"

            # Persist claim ↔ evidence provenance links.
            db.query(ClaimEvidence).filter(
                ClaimEvidence.claim_id.in_([c.id for c in case.claims])
            ).delete(synchronize_session=False)
            for finding in findings:
                relation = str(finding.get("relation", "INCONCLUSIVE")).upper()
                statement = str(finding.get("statement", "")).lower()
                matched_claim = max(
                    case.claims,
                    key=lambda c: len(set(re.findall(r"\w{4,}", statement)) &
                                      set(re.findall(r"\w{4,}", c.text.lower()))),
                    default=None
                )
                if matched_claim:
                    for source in (finding.get("sources", []) or []):
                        ev = next((e for e in case.evidence if e.filename == source), None)
                        if ev:
                            db.add(ClaimEvidence(
                                claim_id=matched_claim.id,
                                evidence_id=ev.id,
                                relation=relation,
                                confidence=float(result.get("confidence", 0.0))
                            ))

            audit(db, case, "AI INVESTIGATION", f"Gemini analysis completed using {result.get('model_used', 'configured model')}.")
            case.updated_at = datetime.utcnow()



        else:
            fallback = {
                "conclusion": "Unverified",
                "confidence": 0.0,
                "summary": (result or {}).get("message", "Gemini analysis was not completed."),
                "findings": [],
                "contradictions": [],
                "evidence_gaps": [{"statement": (result or {}).get("message", "Gemini analysis unavailable."), "sources": []}],
                "next_steps": ["Wait briefly and use Run AI Investigation again. If the problem persists, check Gemini API availability and project limits."]
            }
            db.add(Analysis(
                case_id=case.id,
                category="GEMINI CASE CONCLUSION",
                result=fallback["summary"],
                structured_json=json.dumps(fallback, ensure_ascii=False),
                confidence=0.0
            ))
            case.status = "AI Analysis Pending"
            audit(db, case, "AI INVESTIGATION FAILED", fallback["summary"])

        db.commit()
        return RedirectResponse(f"/case/{case_id}", status_code=303)
    finally:
        db.close()

@app.post("/case/{case_id}/message")
def send_message(case_id: str, body: str = Form(...), sender: str = Form("investigator")):
    db = SessionLocal()
    try:
        case = db.query(Case).filter_by(case_id=case_id).first()
        if not case: raise HTTPException(404, "Case not found")
        db.add(Message(case_id=case.id, sender=sender, body=body))
        audit(db, case, "INVESTIGATOR MESSAGE", "Message sent to anonymous reporter.")
        db.commit()
        return RedirectResponse(f"/case/{case_id}#messages", status_code=303)
    finally:
        db.close()


@app.get("/chat", response_class=HTMLResponse)
def chat_access(request: Request):
    return templates.TemplateResponse(request=request, name="chat_access.html", context={})

@app.post("/chat")
def chat_login(case_id: str = Form(...), access_code: str = Form(...)):
    db = SessionLocal()
    try:
        case = get_case(db, case_id.strip())
        if not case or not verify_token(access_code.strip(), case.reporter_token_hash):
            return RedirectResponse("/chat?error=1", status_code=303)
        return RedirectResponse(f"/chat/{case.case_id}?code={access_code.strip()}", status_code=303)
    finally:
        db.close()

@app.get("/chat/{case_id}", response_class=HTMLResponse)
def chat_room(request: Request, case_id: str, code: str):
    db = SessionLocal()
    try:
        case = get_case(db, case_id)
        if not case or not verify_token(code, case.reporter_token_hash):
            raise HTTPException(403, "Invalid anonymous access code")
        return templates.TemplateResponse(
            request=request,
            name="chat.html",
            context={"case": case, "access_code": code}
        )
    finally:
        db.close()

@app.post("/chat/{case_id}/send")
def chat_send(case_id: str, code: str = Form(...), body: str = Form(...)):
    db = SessionLocal()
    try:
        case = get_case(db, case_id)
        if not case or not verify_token(code, case.reporter_token_hash):
            raise HTTPException(403, "Invalid anonymous access code")
        db.add(Message(case_id=case.id, sender="reporter", body=body))
        db.commit()
        return RedirectResponse(f"/chat/{case_id}?code={code}", status_code=303)
    finally:
        db.close()


@app.get("/evidence/{evidence_id}/file")
def evidence_file(evidence_id: int):
    db = SessionLocal()
    try:
        ev = db.get(Evidence, evidence_id)
        if not ev: raise HTTPException(404)
        current_hash = sha256_file(Path(ev.storage_path))
        if ev.sha256 and current_hash != ev.sha256:
            raise HTTPException(409, "Evidence integrity check failed")
        return FileResponse(ev.storage_path, filename=ev.filename)
    finally:
        db.close()

@app.get("/investigator", response_class=HTMLResponse)
def investigator(request: Request):
    db = SessionLocal()
    try:
        cases = db.query(Case).order_by(Case.updated_at.desc()).all()
        stats = {
            "cases": db.query(func.count(Case.id)).scalar() or 0,
            "evidence": db.query(func.count(Evidence.id)).scalar() or 0,
            "claims": db.query(func.count(Claim.id)).scalar() or 0,
            "gaps": db.query(Analysis).filter_by(category="EVIDENCE GAP").count(),
        }
        return templates.TemplateResponse(request=request, name="investigator.html", context={"cases": cases, "stats": stats})
    finally: db.close()

@app.get("/cases")
def cases_page():
    return RedirectResponse("/investigator")

@app.get("/evidence", response_class=HTMLResponse)
def evidence_page(request: Request):
    db = SessionLocal()
    try:
        return templates.TemplateResponse(request=request, name="evidence.html", context={"evidence": db.query(Evidence).order_by(Evidence.id.desc()).all()})
    finally: db.close()

@app.get("/claims", response_class=HTMLResponse)
def claims_page(request: Request):
    db = SessionLocal()
    try:
        return templates.TemplateResponse(request=request, name="claims.html", context={"claims": db.query(Claim).order_by(Claim.id.desc()).all()})
    finally: db.close()

@app.get("/timelines", response_class=HTMLResponse)
def timelines_page(request: Request):
    db = SessionLocal()
    try:
        return templates.TemplateResponse(request=request, name="timelines.html", context={"events": db.query(TimelineEvent).order_by(TimelineEvent.id.desc()).all()})
    finally: db.close()

@app.get("/messages", response_class=HTMLResponse)
def messages_page(request: Request):
    db = SessionLocal()
    try:
        return templates.TemplateResponse(request=request, name="messages.html", context={"messages": db.query(Message).order_by(Message.id.desc()).all()})
    finally: db.close()


@app.post("/case/{case_id}/ask-ai")
def ask_ai_case(case_id: str, question: str = Form(...)):
    db = SessionLocal()
    try:
        case = get_case(db, case_id)
        if not case:
            raise HTTPException(404, "Case not found")
        media = []
        for ev in case.evidence:
            mime = mimetypes.guess_type(ev.filename)[0] or "application/octet-stream"
            media.append((ev.storage_path, mime, ev.filename))
        result = ask_gemini(
            case.complaint.redacted_text,
            [(p, m) for p, m, _ in media],
            [c.text for c in case.claims],
            question
        )
        answer = result.get("answer") if isinstance(result, dict) else None
        if not answer:
            answer = result.get("message", "AI could not answer the question safely.") if isinstance(result, dict) else str(result)
        db.add(Analysis(
            case_id=case.id,
            category="AI QUESTION",
            result=answer,
            structured_json=json.dumps(result, ensure_ascii=False),
            confidence=float(result.get("confidence", 0.0)) if isinstance(result, dict) else 0.0
        ))
        audit(db, case, "AI QUESTION", question[:500])
        db.commit()
        return RedirectResponse(f"/case/{case_id}", status_code=303)
    finally:
        db.close()

@app.get("/case/{case_id}/report")
def export_case_report(case_id: str):
    db = SessionLocal()
    try:
        case = get_case(db, case_id)
        if not case:
            raise HTTPException(404, "Case not found")
        html = templates.get_template("report_export.html").render(case=case)
        audit(db, case, "REPORT EXPORTED", "Investigation report exported as HTML.")
        db.commit()
        return HTMLResponse(
            html,
            headers={"Content-Disposition": f'attachment; filename="{case.case_id}_investigation_report.html"'}
        )
    finally:
        db.close()

@app.get("/case/{case_id}/audit", response_class=HTMLResponse)
def case_audit(request: Request, case_id: str):
    db = SessionLocal()
    try:
        case = get_case(db, case_id)
        if not case:
            raise HTTPException(404, "Case not found")
        return templates.TemplateResponse(request=request, name="audit.html", context={"case": case})
    finally:
        db.close()

@app.get("/health")
def health():
    return {"status": "ok", "service": "whistleguard"}
