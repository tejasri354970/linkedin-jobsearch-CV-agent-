from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

import requests
import json
import uuid
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from fastapi import UploadFile, File
import pdfplumber
import docx

# ---------------- APP SETUP ----------------

app = FastAPI()

# ✅ CORS (REQUIRED for Chrome extension)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve PDFs
app.mount("/files", StaticFiles(directory="."), name="files")

# ---------------- CONFIG ----------------

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "mistral"  # change if needed

# ---------------- REQUEST MODEL ----------------

class JobRequest(BaseModel):
    jobDesc: str

# ---------------- LOAD CV ----------------

with open("cv.json") as f:
    cv_data = json.load(f)

# ---------------- OLLAMA HELPER ----------------

def ask_ollama(prompt):

    MAX_CHARS = 12000  # safe limit

    if len(prompt) > MAX_CHARS:
        prompt = prompt[:MAX_CHARS]

    r = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False
        },
        timeout=120
    )

    data = r.json()
    return data.get("response", "No response")

# ---------------- AGENT 1: JOB ANALYZER ----------------

def analyze_job(job):

    prompt = f"""
Extract top skills from this job description.
Return comma-separated list only.

JOB:
{job}
"""
    return ask_ollama(prompt)

# ---------------- AGENT 2: RESUME TAILOR ----------------

def tailor_resume(job, skills):

    prompt = f"""
You are a professional ATS resume writer.

Tailor the resume to the job.

JOB:
{job}

CANDIDATE CV:
{master_cv_text}

FOCUS SKILLS:
{skills}

Only output the final resume.
"""
    return ask_ollama(prompt)

# ---------------- AGENT 3: MATCH SCORER ----------------

def score_match(job):

    prompt = f"""
Compare job and candidate CV.

JOB:
{job}

CV:
{cv_data}

Give:

Score: XX%
Reasons:
- ...
- ...
- ...
"""
    return ask_ollama(prompt)

# ---------------- PDF GENERATOR ----------------

def generate_pdf(text):

    filename = f"resume_{uuid.uuid4().hex}.pdf"

    c = canvas.Canvas(filename, pagesize=letter)

    y = 750

    for line in text.split("\n"):
        c.drawString(40, y, line[:90])
        y -= 15

        if y < 40:
            c.showPage()
            y = 750

    c.save()

    return filename

# ---------------- HEALTH CHECK ----------------

@app.get("/")
def home():
    return {"status": "AI Resume Agent running"}

# ---------------- MAIN ENDPOINT ----------------

@app.post("/tailor")
def process(req: JobRequest):

    job = req.jobDesc

    print("\n=== NEW REQUEST ===")
    print("Job length:", len(job))

    skills = analyze_job(job)
    resume = tailor_resume(job, skills)
    match = score_match(job)
    pdf_file = generate_pdf(resume)

    return {
        "resume": resume,
        "match": match,
        "pdf": f"/files/{pdf_file}"
    }

# store in memory
master_cv_text = ""

@app.post("/upload-cv")
async def upload_cv(file: UploadFile = File(...)):

    global master_cv_text

    content = ""

    if file.filename.endswith(".pdf"):
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                content += page.extract_text() + "\n"

    elif file.filename.endswith(".docx"):
        doc = docx.Document(file.file)
        for para in doc.paragraphs:
            content += para.text + "\n"

    else:
        return {"error": "Only PDF or DOCX allowed"}

    master_cv_text = content

    return {"message": "CV uploaded successfully"}

def generate_pdf(text):

    filename = f"resume_{uuid.uuid4().hex}.pdf"

    doc = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()

    story = []

    for line in text.split("\n"):
        if line.strip():
            story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 8))

    doc.build(story)

    return filename