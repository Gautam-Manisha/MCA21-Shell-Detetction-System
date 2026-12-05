# MCA-21 Shell Company & Beneficial Ownership Detector

An explainable, human-in-the-loop corporate risk screening and network intelligence platform built with **FastAPI**, **PostgreSQL**, **LangGraph**, **NetworkX**, **scikit-learn**, **React (Vite)**, and **Gemini API**.

> **Disclaimer:** This system performs automated preliminary screening on public MCA-21 style corporate registry data. Final review and fraud determination always remain with the human investigator.

---

## Architecture Overview

```text
User Prompt / PDF Filing (React Copilot UI)
        │
        ▼
FastAPI Backend (api.py)
        │
        ▼
9-Agent LangGraph Pipeline (pipeline/langgraph_pipeline.py)
  1. Supervisor Agent            -> routes CIN & checks if filing PDF is attached
  2. Document Extraction Agent   -> pdfplumber + pytesseract OCR (AOC-4 / MGT-7)
  3. Entity Resolution Agent     -> rapidfuzz token-sort matching on directors/addresses
  4. Graph Construction Agent    -> builds 1-hop relationship graph from PostgreSQL
  5. Anomaly Reasoning Agent     -> NetworkX cycles, cluster size & hub centrality
  6. Compliance / RAG Agent      -> TF-IDF cosine retrieval over Companies Act, 2013
  7. Verification & ML Agent     -> RandomForest risk probability + signal cross-check
  8. Explanation Agent           -> Gemini API / deterministic evidence-grounded summary
  9. Human Approval Agent        -> investigator Approve / Dismiss persisted in PostgreSQL
```

---

## Key Capabilities

- **Deterministic Rule Engine (`agents/rule_engine.py`):** Flags `SHARED_DIRECTOR` (`> 5` companies), `SHARED_ADDRESS` (`> 10` companies), `CAPITAL_MISMATCH` (`>= 10x` authorized/paid-up ratio), and `STRUCK_OFF_STATUS`.
- **Filing PDF Extraction (`agents/document_extraction_agent.py`):** Extracts CIN, DINs, director names, and capital figures from digital or scanned AOC-4 / MGT-7 PDFs (`data/sample_filings/` includes sample templates).
- **Entity Resolution (`agents/entity_resolution_agent.py`):** Fuzzy string matching (`rapidfuzz`) to cluster director and address spelling variants.
- **Graph Analytics (`agents/anomaly_reasoning_agent.py` & `agents/network_agent.py`):** NetworkX circular ownership cycle detection (`A -> B -> C -> A`), connected component clustering, and degree centrality hub ranking, visualized with `@xyflow/react`.
- **Legal RAG (`vector_store/legal_rag.py` & `agents/compliance_rag_agent.py`):** Retrieves relevant Companies Act, 2013 clauses (`Section 12`, `Section 89`, `Section 90 & SBO Rules`, `Section 165`, `Section 248`, `Section 447`) from `data/legal_corpus/companies_act_clauses.json`.
- **ML Risk Scorer & Ablation Study (`agents/ml_scorer.py`, `agents/verification_agent.py`, `agents/evaluation_agent.py`):** Trains a `RandomForestClassifier` on structural/graph features and compares **Rule-Only vs. ML-Only (5-Fold CV) vs. Hybrid** Precision, Recall, and F1 against Strike-Off ground truth.
- **PDF Investigation Report (`reports/report_generator.py`):** 1-click downloadable Compliance Investigation PDF (`fpdf2`) containing company profile, risk & ML scores, AI summary, directors, legal citations, and human reviewer decision.
- **Gemini-Style Investigation Copilot (`frontend/`):** Single unified chat interface displaying screening status, AI summary, rule evidence, cited legal sections, interactive network graph, 9-agent execution trace, human Approve/Dismiss controls, and PDF export.

---

## Project Structure

```text
├── agents/
│   ├── anomaly_reasoning_agent.py
│   ├── compliance_rag_agent.py
│   ├── document_extraction_agent.py
│   ├── entity_resolution_agent.py
│   ├── evaluation_agent.py
│   ├── explanation_agent.py
│   ├── ml_scorer.py
│   ├── network_agent.py
│   ├── rule_engine.py
│   └── verification_agent.py
├── data/
│   ├── legal_corpus/companies_act_clauses.json
│   └── sample_filings/
├── db/
│   ├── cases_setup.py
│   └── connection.py
├── frontend/src/
│   ├── components/AnalysisCard.jsx
│   ├── components/NetworkGraph.jsx
│   ├── services/api.js
│   └── App.jsx
├── pipeline/
│   └── langgraph_pipeline.py
├── reports/
│   └── report_generator.py
├── tests/
│   ├── test_mvp.py
│   ├── test_phase1.py
│   ├── test_phase2.py
│   ├── test_phase3.py
│   └── test_phase4.py
├── vector_store/
│   └── legal_rag.py
├── api.py
└── requirements.txt
```

---

## Quick Start (Local)

1. Copy `.env.example` to `.env` and configure your PostgreSQL credentials (and optional `GEMINI_API_KEY`):
   ```bash
   cp .env.example .env
   ```
2. Install Python dependencies and initialize the `cases` table:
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
5. Open `http://localhost:5173` in your browser.

---

## API Endpoints

- `GET /health` — Service health check
- `GET /api/companies` — List companies with saved screening & reviewer status
- `POST /api/analyze` — Run the 9-agent LangGraph pipeline for a CIN
- `GET /api/companies/{cin}/network` — 1-hop relationship graph nodes & edges
- `POST /api/cases/{cin}/decision` — Save human investigator `APPROVED` / `DISMISSED` decision
- `GET /api/evaluation` — Run Rule-Only vs. ML-Only vs. Hybrid ablation evaluation
- `POST /api/documents/upload` — Extract fields from an uploaded AOC-4 / MGT-7 PDF
- `GET /api/entity-resolution` — Scan directors & addresses for fuzzy-matched variants
- `GET /api/legal-search?q=...` — Query Companies Act, 2013 clauses via RAG
- `GET /api/cases/{cin}/report` — Download 1-click Compliance Investigation PDF report

---

## Running Tests

```bash
python -m pytest -v
```
