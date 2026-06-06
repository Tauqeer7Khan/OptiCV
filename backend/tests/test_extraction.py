import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "AI Resume Analyzer"}

# Integration tests using mocked files
def test_upload_invalid_extension():
    # Mocking an invalid file extension upload
    response = client.post(
        "/api/v1/upload-resume",
        files={"file": ("test.txt", b"dummy content", "text/plain")}
    )
    assert response.status_code == 400
    assert "Invalid file type" in response.json()["detail"]

# In a real scenario, we'd add test files in a 'test_data' folder and test them.
# Example:
# def test_upload_pdf_resume():
#     with open("tests/test_data/sample.pdf", "rb") as f:
#         response = client.post(
#             "/api/v1/upload-resume",
#             files={"file": ("sample.pdf", f, "application/pdf")}
#         )
#     assert response.status_code == 200
#     data = response.json()
#     assert data["status"] == "success"
#     assert data["data"]["metadata"]["file_name"] == "sample.pdf"
