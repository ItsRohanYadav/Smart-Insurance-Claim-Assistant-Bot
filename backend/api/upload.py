"""File upload API for hospital bills."""
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.tools.document_parser import extract_text_from_pdf, extract_bill_details_from_text

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/bill")
async def upload_bill(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    try:
        contents = await file.read()
        text = extract_text_from_pdf(contents)
        extracted = extract_bill_details_from_text(text)
        return {
            "filename": file.filename,
            "extracted_text": text[:1000],
            "extracted_fields": extracted,
            "full_text": text,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
