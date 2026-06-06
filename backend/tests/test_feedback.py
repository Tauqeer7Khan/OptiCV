import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_quality_scorer_endpoint():
    # Test the synchronous quality scoring endpoint
    payload = {
        "resume_data": {
            "summary": "Experienced software engineer.",
            "skills": ["Python", "Docker"],
            "contact_info": {"email": "test@test.com"},
            "education": [{"raw_text": "B.S. Computer Science"}],
            "experience": [
                {"raw_text": "Software Engineer. Developed API. Increased revenue by 20%."}
            ]
        }
    }
    
    response = client.post("/api/v1/feedback/quality-score", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "overall_score" in data
    # The heuristic should give high scores because of metrics ("20%") and skills
    assert data["experience_score"] > 50

# In a real environment, you'd mock litellm.acompletion to test the async LLM endpoints without making real API calls.
# Example:
# @pytest.mark.asyncio
# @patch('app.services.llm.provider.litellm.acompletion')
# async def test_diagnostics_endpoint(mock_acompletion):
#     mock_acompletion.return_value = MockResponse(...)
