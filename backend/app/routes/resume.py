from fastapi import APIRouter, File, UploadFile, HTTPException

from app.services.pdf_parser import extract_pdf_text
from app.services.text_processor import preprocess_text
from app.services.skill_extractor import extract_skills

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post("/parse")
async def parse_resume(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds 5 MB"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    try:
        raw_text = extract_pdf_text(content)
        cleaned_text = preprocess_text(raw_text)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to extract text from PDF"
        )

    if not cleaned_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in PDF"
        )

    skills = extract_skills(cleaned_text)

    return {
        "filename": file.filename,
        "status": "success",
        "character_count": len(cleaned_text),
        "word_count": len(cleaned_text.split()),
        "extracted_text": cleaned_text,
        "skills": skills,
        "skill_count": len(skills)
    }