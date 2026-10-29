# 🛡️ MCA-21 Shell Company Detection System

[![Python Version](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![Vite](https://img.shields.io/badge/Vite-8.3%2B-646CFF?logo=vite&logoColor=white)](https://vitejs.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An intelligent, multi-agent automated compliance and risk intelligence system designed to screen corporate entities registered under the **Ministry of Corporate Affairs (MCA-21)** in India. The system evaluates entity risk indicators, structural anomalies, shared registered office clusters, and director exposure networks to detect potential shell companies.

---

## 📌 Table of Contents

- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Multi-Agent Pipeline](#-multi-agent-pipeline)
- [Tech Stack](#-tech-stack)
- [Repository Structure](#-repository-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [1. Clone Repository](#1-clone-repository)
  - [2. Database Setup](#2-database-setup)
  - [3. Backend Setup](#3-backend-setup)
  - [4. Frontend Setup](#4-frontend-setup)
- [API Reference](#-api-reference)
- [Running Automated Tests](#-running-automated-tests)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🚀 Key Features

- **Multi-Agent Orchestration**: Modular agents specialized in company intelligence, director network exposure, and address clustering.
- **Rule-Based Risk Engine**: Evaluates capital anomalies (authorized vs. paid-up capital discrepancy), address sharing metrics, and director portfolio density.
- **Address Clustering & Shared Office Detection**: Identifies whether a registered address or building houses an abnormally high number of corporate entities.
- **Director Exposure Analysis**: Maps cross-directorships and flags high exposure across multiple corporate entities.
- **Verification & False-Positive Mitigation**: Validates findings, ensures sufficient data integrity, and issues clear audit disclaimers.
- **Modern Interactive Dashboard**: Premium React dashboard with real-time CIN screening, detailed risk breakdowns, visual indicators, and audit logging.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User([User / Investigator]) -->|Inputs CIN| Frontend[React + Vite Dashboard]
    Frontend -->|POST /analyze| API[FastAPI Backend Server]
    
    subgraph AgenticPipeline [MCA-21 Analysis Pipeline]
        direction TB
        API --> Pipeline[Pipeline Orchestrator]
        Pipeline --> CIA[Company Intelligence Agent]
        Pipeline --> DIA[Director Intelligence Agent]
        Pipeline --> AEA[Address Entity Exposure Agent]
        
        CIA -->|Entity Data| RRE[Risk Rule Engine]
        DIA -->|Director Exposure| RRE
        AEA -->|Address Cluster Data| RRE
        
        RRE --> VA[Verification Agent]
        VA --> RG[Report Generator]
    end

    CIA -.-> DB[(PostgreSQL Database)]
    DIA -.-> DB
    AEA -.-> DB

    RG -->|Structured Risk Report| API
    API -->|JSON Payload| Frontend
```

---

## 🤖 Multi-Agent Pipeline

1. **Company Intelligence Agent (`agents/company_intelligence.py`)**  
   Fetches corporate records from the MCA-21 database using the Corporate Identification Number (CIN). Extracts financial ratios, incorporation details, and corporate standing.

2. **Director Intelligence Agent (`agents/director_intelligence.py`)**  
   Tracks Director Identification Numbers (DIN) across entities to detect overextended directorship networks and potential nominee directors.

3. **Address Entity Agent (`agents/address_entity.py`)**  
   Analyzes company registered office locations and physical building keys to identify shell clusters where dozens or hundreds of entities share identical addresses.

4. **Risk Rule Engine (`agents/risk_rule_engine.py`)**  
   Runs deterministic screening rules (e.g., `CAPITAL_ANOMALY`, `SHARED_REGISTERED_ADDRESS`) to calculate objective risk classifications (`FLAGGED`, `NOT FLAGGED`, `INSUFFICIENT DATA`).

5. **Verification Agent (`agents/verification_agent.py`)**  
   Cross-verifies the risk engine outputs, identifies missing data gaps, flags edge cases requiring manual review, and generates audit disclaimers.

6. **Report Generator (`agents/report_generator.py`)**  
   Compiles multi-source intelligence into an exportable, standardized compliance audit report.

---

## 💻 Tech Stack

- **Backend**: Python 3.11+, FastAPI, Pydantic, Psycopg 3, Python-dotenv
- **Frontend**: React 19, Vite 8, Lucide React, Modern Vanilla CSS Design System
- **Database**: PostgreSQL (MCA-21 entity records & relational mappings)
- **Testing**: Pytest

---

## 📂 Repository Structure

```text
MCA21-Shell-Detection-System/
├── agents/                       # Specialized AI/Intelligence Agents
│   ├── address_entity.py         # Address clustering & shared office analysis
│   ├── company_intelligence.py   # Company record retrieval & profiling
│   ├── director_intelligence.py  # Director network & exposure tracking
│   ├── report_generator.py       # Final audit report formatting
│   ├── risk_rule_engine.py       # Deterministic risk scoring rules
│   └── verification_agent.py     # Cross-validation & missing data verification
├── db/
│   └── connection.py             # PostgreSQL connection pool manager
├── frontend/                     # React + Vite Dashboard
│   ├── public/                   # Static assets & SVG icons
│   ├── src/                      # React source components & styles
│   ├── package.json              # NPM dependencies & scripts
│   └── vite.config.js            # Vite build configuration
├── test_address_entity.py        # Tests for Address Entity Agent
├── test_company_intelligence.py  # Tests for Company Intelligence Agent
├── test_director_intelligence.py # Tests for Director Intelligence Agent
├── test_risk_rule_engine.py      # Tests for Risk Rule Engine
├── test_verification_agent.py    # Tests for Verification Agent
├── api.py                        # FastAPI REST API application
├── pipeline.py                   # Master analysis orchestrator & CLI
├── requirements.txt              # Python project dependencies
├── .env.example                  # Environment variables template
├── .gitignore                    # Git ignore configuration
├── LICENSE                       # MIT License
└── README.md                     # Project documentation
```

---

## 🛠️ Getting Started

### Prerequisites

- **Python**: Version `3.11` or higher
- **Node.js**: Version `18.x` or higher (`npm` included)
- **PostgreSQL**: Running instance with MCA-21 dataset schema

---

### 1. Clone Repository

```bash
git clone https://github.com/Gautam-Manisha/MCA21-Shell-Detetction-System.git
cd MCA21-Shell-Detetction-System
```

---

### 2. Database & Environment Setup

Copy `.env.example` to create your local `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your PostgreSQL database credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=mca21_shell_detection
DB_USER=postgres
DB_PASSWORD=your_password
```

---

### 3. Backend Setup

Create and activate a virtual environment:

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

The API will be accessible at `http://127.0.0.1:8000` (Interactive docs at `http://127.0.0.1:8000/docs`).

---

### 4. Frontend Setup

Navigate into the frontend directory and install dependencies:

```bash
cd frontend
npm install
```

Start the development server:

```bash
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 📡 API Reference

### Health Check

```http
GET /
```

**Response:**
```json
{
  "message": "MCA-21 Risk Intelligence API is running"
}
```

### Analyze Company

```http
POST /analyze
Content-Type: application/json
```

**Request Body:**
```json
{
  "cin": "U72900DL2018PTC123456"
}
```

**Response (Sample):**
```json
{
  "cin": "U72900DL2018PTC123456",
  "status": "FLAGGED",
  "review_required": true,
  "indicators": [
    "CAPITAL_ANOMALY",
    "SHARED_REGISTERED_ADDRESS"
  ],
  "evidence": {
    "capital_ratio": 25.4,
    "shared_address_count": 18
  },
  "company": {
    "company_name": "EXAMPLE VENTURES PVT LTD",
    "status": "Active"
  },
  "disclaimer": "Automated preliminary screening. Manual verification required."
}
```

---

## 🧪 Running Automated Tests

Run all unit tests using `pytest`:

```bash
pytest -v
```

Or run individual test suites:

```bash
python test_risk_rule_engine.py
python test_verification_agent.py
python test_company_intelligence.py
python test_director_intelligence.py
python test_address_entity.py
```

---

## ⚖️ Disclaimer

This system is an automated risk-flagging and decision-support tool designed for screening purposes. A flag does not constitute a legal determination of wrongdoing. All findings should be verified by authorized compliance officers or regulatory bodies.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
