# MCA-21 Shell Company & Beneficial Ownership Detector

A preliminary corporate screening and relationship-network investigation tool built with **FastAPI**, **PostgreSQL**, **React (Vite)**, and **Gemini API**.

> **Disclaimer:** This system performs automated preliminary screening on public MCA-21 style registry data. Final review and fraud determination always remain with the human investigator.

## Features
- **Deterministic Rule Engine (`agents/rule_engine.py`):** Flags `SHARED_DIRECTOR` (`> 5` companies), `SHARED_ADDRESS` (`> 10` companies), `CAPITAL_MISMATCH` (`>= 10x` authorized/paid-up ratio), and `STRUCK_OFF_STATUS`.
- **Network Graph (`agents/network_agent.py`):** 1-hop relationship graph linking companies, directors, shared buildings/addresses, and parent/subsidiary ownership.
- **Plain-Language AI Summary (`agents/explanation_agent.py`):** Uses Gemini API (when `GEMINI_API_KEY` is configured in `.env`) or a structured template fallback strictly from rule evidence.
- **Filing PDF Extraction (`agents/document_extraction_agent.py`):** Extracts CIN, DINs, director names, and capital figures from AOC-4 / MGT-7 PDFs (`pdfplumber` + optional `pytesseract` OCR).
- **Entity Resolution (`agents/entity_resolution_agent.py`):** Fuzzy string matching (`rapidfuzz`) to cluster director and address spelling variants.
- **Dataset Evaluation (`agents/evaluation_agent.py`):** Computes Precision, Recall, and F1 against Strike-Off ground truth.
- **Conversational Copilot UI (`frontend/`):** Gemini-style chat interface displaying all screening results, graphs, and human Approve/Dismiss controls in one place.

## Quick Start (Local)
1. Copy `.env.example` to `.env` and fill in your PostgreSQL credentials (and optional `GEMINI_API_KEY`).
2. Install Python dependencies and create the `cases` table:
   ```bash
   pip install -r requirements.txt
   python -m db.cases_setup
   ```
3. Start the FastAPI backend:
   ```bash
   uvicorn api:app --reload --host 127.0.0.1 --port 8000
   ```
4. Start the React frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
5. Run tests:
   ```bash
   python -m pytest -v
   ```
