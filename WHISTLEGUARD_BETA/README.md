# WhistleGuard — Final Multimodal Build

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:GEMINI_API_KEY="YOUR_NEW_ROTATED_KEY"
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

### AI pipeline

Complaint + multiple media -> Gemini multimodal analysis -> structured JSON -> SQLite -> Case UI.

The AI conclusion card displays:
- decision
- confidence
- findings
- contradictions
- evidence gaps
- next verification steps
- source filenames

The app never hardcodes an API key.

### Security

Rotate any API key previously pasted into chat. Set the replacement only as an environment variable.

Anonymous reporter access uses a random access code; only its hash is stored.

Each case also creates a redacted `protected_data/PII_Protected_data_<CASE_ID>.txt`.

### Note

WhistleGuard is an evidence-analysis aid. Its conclusions should be reviewed by an authorized investigator and should not be treated as an autonomous judicial decision.


## Resilience
Gemini 429/503 capacity errors are retried with exponential backoff and a model fallback list. If Gemini remains unavailable, the case is saved safely with a retry state instead of returning HTTP 500.

## Beta additions
- Claim-to-evidence provenance links from AI findings.
- SHA-256 evidence integrity verification.
- Investigator "Ask AI about this case" workflow.
- Per-case audit trail.
- Downloadable HTML investigation report.
- `/health` endpoint for a simple service check.
