import pytest
from fastapi.testclient import TestClient


class TestLeadsAPI:
    def test_list_leads(self, client, sample_lead):
        """Test listing leads"""
        response = client.get("/api/leads/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_lead(self, client, sample_lead):
        """Test getting lead by ID"""
        response = client.get(f"/api/leads/{sample_lead.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_lead.id
        assert data["phone"] == sample_lead.phone
        assert "contacts" in data

    def test_get_lead_not_found(self, client):
        """Test getting non-existent lead"""
        response = client.get("/api/leads/99999")
        assert response.status_code == 404

    def test_get_lead_with_contacts(self, client, db_session, sample_lead, sample_source):
        """Test getting lead with multiple contacts"""
        from app.models import Contact
        contact1 = Contact(lead_id=sample_lead.id, source_id=sample_source.id, status="active")
        contact2 = Contact(lead_id=sample_lead.id, source_id=sample_source.id, status="closed")
        db_session.add_all([contact1, contact2])
        db_session.commit()

        response = client.get(f"/api/leads/{sample_lead.id}")
        assert response.status_code == 200
        data = response.json()
        assert len(data["contacts"]) == 2

