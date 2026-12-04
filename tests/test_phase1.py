from fastapi.testclient import TestClient
from fpdf import FPDF

from agents.document_extraction_agent import parse_filing_fields
from agents.entity_resolution_agent import find_similar_clusters, normalize_text
from api import app

client = TestClient(app)


def test_parse_filing_fields_extracts_mca_data():
    sample_text = (
        "Form AOC-4 Annual Filing\n"
        "CIN: U12345KA2019PTC098765\n"
        "Director Name: Rajesh Kumar\n"
        "DIN: 01234567\n"
        "Authorized Capital: Rs. 10,00,000\n"
        "Paid-Up Capital: Rs. 10,000\n"
    )
    fields = parse_filing_fields(sample_text)
    assert "U12345KA2019PTC098765" in fields["cins_found"]
    assert "01234567" in fields["dins_found"]
    assert fields["authorized_capital"] == 1000000.0
    assert fields["paid_up_capital"] == 10000.0


def test_entity_resolution_clusters_variants():
    items = [
        {"din": "D1", "name": "Rajesh Kumar Sharma"},
        {"din": "D2", "name": "Sharma, Rajesh Kumar"},
        {"din": "D3", "name": "Priya Verma"},
    ]
    clusters = find_similar_clusters(items, label_key="name", id_key="din", threshold=80)
    assert len(clusters) == 1
    assert clusters[0]["canonical_id"] == "D1"
    assert clusters[0]["variants"][0]["id"] == "D2"
    assert normalize_text("R.K. Sharma!") == "r k sharma"


def test_upload_pdf_and_entity_resolution_endpoints(tmp_path):
    pdf_path = tmp_path / "sample_aoc4.pdf"
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(0, 10, text="CIN: U12345KA2019PTC098765", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text="Director Name: Rajesh Kumar", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text="DIN: 09876543", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text="Authorized Capital: 500000", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 10, text="Paid-Up Capital: 10000", new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(pdf_path))

    with open(pdf_path, "rb") as f:
        upload_res = client.post(
            "/api/documents/upload",
            files={"file": ("sample_aoc4.pdf", f, "application/pdf")},
        )
    assert upload_res.status_code == 200
    body = upload_res.json()
    assert body["extraction_method"] == "pdfplumber_text"
    assert "U12345KA2019PTC098765" in body["fields"]["cins_found"]
    assert "09876543" in body["fields"]["dins_found"]

    er_res = client.get("/api/entity-resolution?threshold=82")
    assert er_res.status_code == 200
    er_body = er_res.json()
    assert er_body["directors_scanned"] > 0
    assert er_body["addresses_scanned"] > 0
