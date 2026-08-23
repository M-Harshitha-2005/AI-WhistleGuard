# 🛡️ AI WhistleGuard

### Anonymous Whistleblowing & Evidence Integrity Platform

> **Protect the reporter. Preserve the evidence. Let humans decide.**

**Presented by — Tech_Spark**

- **M Harshitha**
- **K Pranavi Raj**

---

## 📌 Project Overview

**AI WhistleGuard** is a privacy-focused investigation platform designed to help organizations process anonymous workplace misconduct reports and analyze submitted evidence.

The platform combines:

- 🔐 Anonymous case access
- 🛡️ PII detection and redaction
- 👤 Identity protection
- 📂 Multimodal evidence analysis
- 🔎 Evidence integrity analysis
- 🤖 AI-assisted investigation
- ⚠️ Contradiction detection
- 🧩 Evidence-gap detection
- 📋 Investigation summaries
- 👨‍💼 Human-in-the-loop decision making

> **Important:** AI WhistleGuard assists investigators. It does **not** autonomously decide whether a person is guilty. The final decision always remains with an authorized human investigator.

---

## 🎯 Problem Statement

Organizations receive workplace misconduct complaints containing sensitive information such as:

- Employee identities
- Confidential company information
- Financial records
- Emails and documents
- Screenshots and images
- CSV / Excel records

Traditional complaint systems mainly focus on **collecting and storing complaints**. Investigators may still have to manually:

- Read multiple documents
- Identify important claims
- Separate facts from allegations
- Compare claims with evidence
- Find contradictions
- Identify missing evidence
- Build an investigation timeline
- Prepare an investigation summary

This process can be time-consuming, and important information may be overlooked.

### Our Goal

> **Protect the whistleblower while transforming messy complaints and evidence into structured investigation intelligence.**

---

## 💡 Proposed Solution

AI WhistleGuard provides an integrated investigation workflow:

```text
Anonymous Report
       ↓
Privacy Protection
       ↓
AI Complaint Analysis
       ↓
Evidence Processing
       ↓
Evidence Analysis
       ↓
Evidence Integrity
       ↓
AI Investigation Workflow
       ↓
Responsible AI Assessment
       ↓
Investigator Dashboard
       ↓
Human Final Decision
```

---

# ✨ Key Features

## 🔐 1. Anonymous Reporting

The whistleblower can submit a complaint without directly exposing their identity.

### Features

- Anonymous complaint submission
- Case ID generation
- Anonymous access token
- Token-based case access
- Anonymous communication

---

## 🔒 2. Privacy & Security

The platform protects sensitive reporter information.

### Features

- PII detection
- PII redaction
- Anonymous token generation
- SHA-256 hashing
- Protected identity information
- Case-level access
- Evidence integrity verification

### Example

**Original:**

```text
My name is Rahul Sharma.
My employee ID is EMP45821.
```

↓

**PII Detection + Redaction**

↓

**Protected:**

```text
My name is [REDACTED].
My employee ID is [REDACTED].
```

---

## 🤖 3. Generative AI

**Gemini** acts as the main AI engine.

It helps with:

- Complaint understanding
- Claim extraction
- Claim / fact analysis
- Evidence analysis
- Investigation summaries
- Contradiction analysis
- Evidence-gap detection
- Suggested verification steps
- Investigator AI queries

> **Simple explanation:** Gemini = **AI Brain**

---

## 📂 4. Multimodal Evidence Processing

AI WhistleGuard supports different evidence types:

| Evidence Type | Processing |
|---|---|
| 📄 PDF | PDF text extraction |
| 📄 DOCX | Word document extraction |
| 📊 CSV | Structured data processing |
| 📊 Excel | Spreadsheet processing |
| 🖼️ Image | Multimodal AI analysis |

### PDF

PDF text is extracted and prepared for analysis.

### DOCX

Word document content is extracted for investigation.

### CSV / Excel

Structured records are processed for evidence analysis.

### Images

Images can be analyzed using Gemini's multimodal capabilities.

---

## 🔎 5. Evidence Intelligence

The system analyzes the relationship between complaints, claims, and evidence.

It can identify:

- Supporting evidence
- Contradicting evidence
- Unverified claims
- Evidence gaps
- Source files
- Confidence
- Suggested next verification steps

### Example

**Claim**

> "The financial transaction was modified."

↓

**Evidence**

- Transaction Report
- Screenshot
- Email

↓

**AI Analysis**

**Transaction modification → Supported**

---

**Second Claim**

> "The manager performed the modification."

↓

**AI Analysis**

**Manager involvement → Unverified**

↓

**Evidence Gap**

> Direct audit-log evidence is required.

---

## 🧠 6. AI Investigation Workflow

The system transforms unstructured information into structured investigation intelligence.

```text
Messy Complaint
      +
Multiple Evidence Files
      ↓
   AI Analysis
      ↓
    Claims
      +
   Evidence
      +
 Contradictions
      +
  Evidence Gaps
      ↓
Investigation Intelligence
```

The investigator can then review the AI-generated findings.

---

## ⚖️ 7. Responsible AI

AI WhistleGuard does **not** automatically declare anyone guilty.

Findings can instead be represented as:

- ✅ Supported
- 🟡 Partially Substantiated
- ❌ Contradicted
- ⚪ Unverified
- 🔎 Evidence Gap

### Example

❌ **AI should NOT say:**

> "The manager is guilty."

✅ **Instead:**

> "The available evidence partially supports the claim, but additional verification is required."

This ensures that important decisions remain under human control.

---

## 👨‍💼 8. Human-in-the-Loop

The investigator remains responsible for the final decision.

The investigator can:

- Review cases
- Review complaints
- Review claims
- Review evidence
- Review AI findings
- Ask AI questions
- Check contradictions
- Check evidence gaps
- Request additional information
- Communicate anonymously with the whistleblower
- Review audit information
- Make the final decision

### Decision Workflow

```text
AI Analysis
     ↓
Human Review
     ↓
Investigator Decision
```

---

# 🔄 Complete Project Pipeline

```text
                         👤 WHISTLEBLOWER
                                │
                                ▼
                  ┌────────────────────────┐
                  │ 1. ANONYMOUS REPORTING │
                  │                        │
                  │ Complaint Submission   │
                  │ Case ID                │
                  │ Anonymous Token        │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 2. PRIVACY & SECURITY  │
                  │                        │
                  │ PII Detection          │
                  │ PII Redaction          │
                  │ Token Hashing           │
                  │ Protected Identity     │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 3. AI COMPLAINT        │
                  │    INTELLIGENCE        │
                  │                        │
                  │ Gemini AI              │
                  │ Claim Extraction       │
                  │ Claim / Fact Analysis  │
                  │ Complaint Understanding│
                  └───────────┬────────────┘
                              │
                              ▼
                       📂 EVIDENCE UPLOAD
                              │
                  ┌───────────┼───────────┐
                  ▼           ▼           ▼
               📄 PDF      📊 CSV      🖼️ IMAGE
               DOCX       EXCEL
                  │           │           │
                  ▼           ▼           ▼
               PyPDF      Pandas /     Gemini
               DOCX       OpenPyXL     Multimodal
                  └───────────┼───────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 4. EVIDENCE ANALYSIS   │
                  │                        │
                  │ Evidence Findings      │
                  │ Source Files            │
                  │ Confidence              │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 5. EVIDENCE INTEGRITY  │
                  │                        │
                  │ Claim ↔ Evidence       │
                  │ Supporting Evidence    │
                  │ Contradictions         │
                  │ Evidence Gaps          │
                  │ Source Provenance      │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 6. AI INVESTIGATION    │
                  │    WORKFLOW             │
                  │                        │
                  │ Evidence Assessment    │
                  │ Investigation Summary   │
                  │ Confidence              │
                  │ AI Queries              │
                  │ Follow-up Questions     │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 7. RESPONSIBLE AI      │
                  │                        │
                  │ Supported              │
                  │ Partially Substantiated│
                  │ Contradicted            │
                  │ Unverified              │
                  │ Evidence Gaps           │
                  │ No Automatic Guilt      │
                  └───────────┬────────────┘
                              │
                              ▼
                  ┌────────────────────────┐
                  │ 8. INVESTIGATOR        │
                  │    DASHBOARD           │
                  │                        │
                  │ Claims                 │
                  │ Evidence               │
                  │ Findings               │
                  │ Contradictions         │
                  │ Evidence Gaps          │
                  │ Timeline / Case Data   │
                  │ Audit Trail            │
                  └───────────┬────────────┘
                              │
                              ▼
                       👨‍💼 HUMAN INVESTIGATOR
                              │
                              ▼
                         FINAL DECISION
```

---

# 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| **Python** | Main application logic and AI processing |
| **FastAPI** | Backend APIs and application routes |
| **Uvicorn** | Runs the FastAPI application |
| **HTML / CSS / JavaScript** | Frontend interface |
| **Gemini API** | Generative and multimodal AI analysis |
| **SQLAlchemy** | Relational database operations |
| **SQLite** | Lightweight relational database |
| **PyPDF** | PDF text extraction |
| **python-docx** | DOCX processing |
| **Pandas** | CSV and structured data processing |
| **OpenPyXL** | Excel processing |
| **Pillow** | Image processing |
| **Regex** | PII pattern detection |
| **hashlib** | SHA-256 hashing |
| **secrets** | Secure random token generation |
| **Pydantic** | API data validation |
| **python-multipart** | File upload handling |

### Technology Details

#### Python

**Use in Project:** Handles complaint processing, evidence processing, security functions, database operations, and AI integration.

#### FastAPI

**Use in Project:** Handles complaint submission, case management, evidence uploads, investigation processing, and AI requests.

#### Uvicorn

**Use in Project:** Runs the AI WhistleGuard backend application.

#### HTML / CSS / JavaScript

**Use in Project:** Builds the whistleblower interface, case pages, investigator dashboard, evidence screens, AI analysis pages, and interactions.

#### Gemini API

**Use in Project:** Performs complaint understanding, claim extraction, evidence analysis, contradiction detection, evidence-gap analysis, summaries, and investigator assistance.

> **Gemini = AI Brain**

#### SQLAlchemy

**Use in Project:** Manages database operations for cases, complaints, evidence, messages, investigation results, and audit information.

#### SQLite

**Use in Project:** Stores case, complaint, evidence, investigation, and communication data.

#### PyPDF

**Use in Project:** Processes uploaded PDF evidence before AI analysis.

#### python-docx

**Use in Project:** Extracts text from uploaded DOCX evidence.

#### Pandas

**Use in Project:** Processes CSV and tabular evidence.

#### OpenPyXL

**Use in Project:** Processes XLSX evidence.

#### Pillow

**Use in Project:** Supports image evidence processing.

#### Regex

**Use in Project:** Detects common PII such as:

- Email addresses
- Phone numbers
- Employee IDs
- Other identifiable patterns

#### hashlib

**Use in Project:** Creates SHA-256 hashes for anonymous tokens and evidence integrity verification.

#### secrets

**Use in Project:** Generates anonymous access tokens.

#### Pydantic

**Use in Project:** Validates incoming application and API data.

#### python-multipart

**Use in Project:** Supports complaint and evidence file uploads.

---

# 🌐 Core Domains

## 🤖 Generative AI

**Use in Project:**

- Complaint understanding
- Claim extraction
- Evidence analysis
- Investigation summaries
- Investigator assistance

## 🧠 Multimodal AI

**Use in Project:**

- Image evidence analysis
- Document content analysis
- Combined complaint and evidence understanding

## 🔎 Evidence Intelligence

**Use in Project:**

- Claim-evidence mapping
- Evidence assessment
- Contradiction detection
- Evidence-gap detection
- Source linking
- Investigation summaries

## 🔐 Cybersecurity & Privacy

**Use in Project:**

- Anonymous reporting
- PII detection
- PII redaction
- Token-based access
- SHA-256 hashing
- Identity protection
- Evidence integrity

## ⚖️ Responsible AI

**Use in Project:**

- No automatic guilt
- Uncertainty handling
- Evidence-based assessment
- Misuse safeguards
- Human approval

## 👨‍💼 Human-in-the-Loop AI

AI assists the investigator while the human remains responsible for reviewing evidence and making the final decision.

---

# 🔐 Privacy & Security

### Anonymous Access

```text
Whistleblower
      ↓
Anonymous Case
      ↓
Secure Token
      ↓
SHA-256 Hash
      ↓
Case Access
```

### PII Protection

```text
Complaint
    ↓
PII Detection
    ↓
PII Redaction
    ↓
AI Analysis
    ↓
Investigator
```

### Evidence Integrity

```text
Evidence File
      ↓
SHA-256 Hash
      ↓
Integrity Reference
```

---

# 📊 Example Investigation

### Complaint

> "My manager changed a financial transaction without authorization."

### Evidence

```text
transaction_report.csv
email.pdf
screenshot.png
```

### AI Output

**Claim:**  
Financial transaction was modified.

**Evidence:**  
Transaction report supports the modification.

**Evidence:**  
Screenshot supports the transaction details.

**Claim:**  
Manager performed the modification.

**Assessment:**  
Unverified.

**Evidence Gap:**  
No direct evidence identifies who performed the modification.

**Suggested Verification:**  
Check system audit logs.

> The system does not automatically conclude that the manager is guilty. The investigator reviews the evidence and makes the final decision.

---

# 👨‍💼 Investigator Workflow

```text
Investigator Dashboard
        ↓
Select Case
        ↓
Review Complaint
        ↓
Review Claims
        ↓
Review Evidence
        ↓
Review AI Findings
        ↓
Check Contradictions
        ↓
Check Evidence Gaps
        ↓
Ask AI Questions
        ↓
Request Follow-up
        ↓
Review Audit Trail
        ↓
Final Human Decision
```

---

# 💬 Anonymous Communication

The platform can support communication between the whistleblower and investigator without directly revealing the reporter's identity.

```text
Investigator
      ↓
Anonymous Message
      ↓
Whistleblower
      ↓
Anonymous Response
      ↓
Investigator
```

This allows investigators to request additional information while preserving the anonymous case workflow.

---

# 📁 Project Structure

```text
WHISTLEGUARD_BETA/
│
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   │
│   ├── services/
│   │   ├── gemini.py
│   │   ├── investigation.py
│   │   ├── media.py
│   │   ├── security.py
│   │   └── integrity.py
│   │
│   ├── templates/
│   │   ├── landing.html
│   │   ├── report.html
│   │   ├── submitted.html
│   │   ├── case.html
│   │   ├── investigator.html
│   │   ├── evidence.html
│   │   ├── claims.html
│   │   ├── timelines.html
│   │   ├── messages.html
│   │   ├── chat.html
│   │   ├── chat_access.html
│   │   ├── audit.html
│   │   └── report_export.html
│   │
│   └── static/
│       ├── css/
│       │   └── app.css
│       └── js/
│           └── app.js
│
├── protected_data/
├── uploads/
├── whistleguard.db
└── requirements.txt
```

---

# 🚀 Installation

## 1. Clone the Repository

```bash
git clone <your-github-repository-url>
```

## 2. Open the Project

```bash
cd WHISTLEGUARD_BETA
```

## 3. Create a Virtual Environment

```bash
python -m venv .venv
```

## 4. Activate the Virtual Environment

### Windows PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

### Windows CMD

```cmd
.venv\Scripts\activate
```

## 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

---

# 🔑 Gemini API Key

Set your Gemini API key as an environment variable.

### Windows PowerShell

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

### Check Whether It Is Set

```powershell
if ($env:GEMINI_API_KEY) {
    Write-Host "Gemini API key is set"
} else {
    Write-Host "API key is NOT set"
}
```

> ⚠️ **Security:** Never commit your real Gemini API key to GitHub.

---

# ▶️ Run the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

### Application

```text
http://127.0.0.1:8000
```

### Health Check

```text
http://127.0.0.1:8000/health
```

---

# 🧪 Demo Workflow

For a complete demonstration:

```text
1. Open AI WhistleGuard
        ↓
2. Submit anonymous complaint
        ↓
3. Receive Case ID / Token
        ↓
4. Upload evidence
        ↓
5. Run AI analysis
        ↓
6. Review extracted claims
        ↓
7. Review evidence findings
        ↓
8. Check contradictions
        ↓
9. Check evidence gaps
        ↓
10. Open investigator dashboard
        ↓
11. Ask AI follow-up question
        ↓
12. Review case
        ↓
13. Human makes final decision
```

---

# 🏆 Innovation

AI WhistleGuard combines:

```text
Anonymous Whistleblowing
          +
Privacy Protection
          +
Generative AI
          +
Multimodal Evidence Analysis
          +
Evidence Integrity
          +
Responsible AI
          +
Human Investigation
```

Unlike a normal complaint-management system, AI WhistleGuard does more than store complaints.

Unlike a normal chatbot, it connects the complaint with the submitted evidence and highlights:

- Supporting evidence
- Contradictions
- Evidence gaps
- Unverified claims
- Suggested verification steps

---

# 🎯 What AI Actually Solves

The main AI problem is:

> **Converting messy complaints and multiple evidence files into structured, evidence-based investigation intelligence.**

### AI Pipeline

```text
Messy Complaint
      ↓
Claim Extraction
      ↓
Evidence Analysis
      ↓
Claim ↔ Evidence Comparison
      ↓
Contradiction Detection
      ↓
Evidence Gap Detection
      ↓
Investigation Summary
      ↓
Verification Suggestions
```

The AI therefore reduces the investigator's manual work while keeping the final decision with the human.

---

# 🛡️ Responsible AI Statement

AI WhistleGuard is designed as an **investigation-assistance platform**, not an autonomous judgment system.

The platform:

- Does not automatically determine guilt
- Separates claims from evidence
- Highlights uncertainty
- Identifies evidence gaps
- Provides verification suggestions
- Keeps the investigator in control of the final decision

> **Protect the reporter. Preserve the evidence. Let humans decide.**

---

## 👥 Team

**Tech_Spark**

- **M Harshitha**
- **K Pranavi Raj**

---

<p align="center">
  <strong>AI WhistleGuard</strong><br>
  Anonymous Whistleblowing • Evidence Integrity • Responsible AI
</p>
