from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import csv
from io import StringIO
import httpx
import uvicorn

from . import models, schemas
from .database import Base, engine, get_db
from .config import settings

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Loan Eligibility Engine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/upload-users", response_model=schemas.CSVUploadResponse)
async def upload_users_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")

    content = await file.read()
    try:
        decoded = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded.")

    reader = csv.DictReader(StringIO(decoded))
    required_columns = {"user_id", "email", "monthly_income", "credit_score", "employment_status", "age"}
    if not required_columns.issubset(set(reader.fieldnames or [])):
        raise HTTPException(
            status_code=400,
            detail=f"CSV must contain columns: {', '.join(sorted(required_columns))}",
        )

    inserted = 0
    for row in reader:
        try:
            user = models.User(
                user_id=row["user_id"],
                email=row["email"],
                monthly_income=float(row["monthly_income"]),
                credit_score=int(row["credit_score"]),
                employment_status=row["employment_status"],
                age=int(row["age"]),
            )
            db.add(user)
            inserted += 1
        except Exception:
            # skip bad rows but continue processing file
            db.rollback()
            continue

    db.commit()

    # Trigger n8n webhook for matching workflow (Workflow B)
    trigger_status = "skipped"
    if settings.N8N_MATCHING_WEBHOOK_URL:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    settings.N8N_MATCHING_WEBHOOK_URL,
                    json={"event": "users_csv_processed"},
                )
            trigger_status = f"triggered ({resp.status_code})"
        except Exception:
            trigger_status = "failed"

    return schemas.CSVUploadResponse(
        rows_inserted=inserted,
        n8n_trigger_status=trigger_status,
    )

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
