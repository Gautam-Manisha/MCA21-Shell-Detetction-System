
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from pipeline import analyze_company

app = FastAPI(
    title="MCA-21 Risk Intelligence API",
    description="Rule-based company risk screening",
    version="1.0.0",
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    cin: str = Field(min_length=1, max_length=21)


@app.get("/")
def home():
    return {"message": "MCA-21 Risk Intelligence API is running"}


@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    cin = request.cin.strip().upper()

    try:
        result = analyze_company(cin)
        return result
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Company analysis failed. Check the server logs.",
        ) from exc
