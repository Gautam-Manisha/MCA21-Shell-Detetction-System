
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

from pipeline import analyze_company
from agents.network_intelligence import get_company_network


app = FastAPI(
    title="MCA-21 Risk Intelligence API",
    description=(
        "Company screening and corporate network intelligence "
        "using PostgreSQL data."
    ),
    version="1.1.0",
)


# CORS: allow the local Vite frontend.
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
    return {
        "message": "MCA-21 Risk Intelligence API is running",
        "version": "1.1.0",
        "endpoints": {
            "health": "/health",
            "analyze": "/analyze",
            "network": "/api/companies/{cin}/network",
            "documentation": "/docs",
        },
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    cin = request.cin.strip().upper()

    try:
        result = analyze_company(cin)
        return result
    except Exception as exc:
        # Details are logged server-side, not exposed to the client.
        print(f"Company analysis failed for {cin}: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Company analysis failed. Check the server logs.",
        ) from exc


@app.get("/api/companies/{cin}/network")
def company_network(cin: str):
    """Return the company's direct corporate network graph."""

    cin = cin.strip().upper()

    if not cin or len(cin) > 21:
        raise HTTPException(
            status_code=400,
            detail="Invalid company identifier.",
        )

    try:
        result = get_company_network(cin)

        # A missing company is represented by an empty graph
        # and a descriptive error from the network module.
        if (
            not result.get("nodes")
            and "Company record not found." in result.get("errors", [])
        ):
            raise HTTPException(
                status_code=404,
                detail="Company was not found in the database.",
            )

        return result

    except HTTPException:
        raise
    except Exception as exc:
        print(f"Network analysis failed for {cin}: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Network analysis failed. Check the server logs.",
        ) from exc
