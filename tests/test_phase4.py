from fastapi.testclient import TestClient

from reports.report_generator import generate_case_pdf
from api import app

client = TestClient(app)


def test_generate_case_pdf_returns_valid_pdf():
    pdf_bytes = generate_case_pdf("AAA-0103")
    assert pdf_bytes is not None
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000


def test_download_report_endpoint():
    res = client.get("/api/cases/AAA-0103/report")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF")

    missing = client.get("/api/cases/NONEXISTENT_CIN_999/report")
    assert missing.status_code == 404
