def tailor_resume(job, skills):

    prompt = f"""
You are a senior resume writer.

IMPORTANT RULES:

- NO markdown
- NO ** symbols
- NO special formatting
- NO lines like ----
- Plain professional text only
- ATS-friendly formatting

Use this structure EXACTLY:

Name
Title
Contact

Professional Summary

Key Skills (comma separated)

Professional Experience
Company | Role | Dates
• bullet points

Education

JOB DESCRIPTION:
{job}

CANDIDATE CV:
{master_cv_text}

Tailor resume strongly to match the job.
Do not invent fake experience.
Return clean resume text only.
Keep 70% original CV,
Tailor only 30% to job.
If candidate already worked at similar company,
focus on transferable impact, not repeating same job.
If candidate already has similar role,
highlight transferable achievements and scale impact.
"""
    return ask_ollama(prompt)
