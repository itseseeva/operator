import pytest
from fastapi.testclient import TestClient
from app.models import Lead, Contact


class TestContactsAPI:
    def test_create_contact_with_new_lead(self, client, sample_source, sample_operator, sample_operator_weight):
        """Test creating contact with new lead"""
        response = client.post("/api/contacts/", json={
            "source_id": sample_source.id,
            "phone": "+79991234567",
            "name": "New Lead",
            "message": "Hello"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["source_id"] == sample_source.id
        assert data["operator_id"] == sample_operator.id  # Should be assigned
        assert data["status"] == "active"
        assert data["message"] == "Hello"
        assert "lead" in data

    def test_create_contact_with_existing_lead(self, client, db_session, sample_source, sample_operator, sample_operator_weight):
        """Test creating contact for existing lead"""
        # Create existing lead
        lead = Lead(phone="+79991234567", name="Existing Lead")
        db_session.add(lead)
        db_session.commit()

        response = client.post("/api/contacts/", json={
            "source_id": sample_source.id,
            "phone": "+79991234567",
            "message": "Another message"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["lead"]["phone"] == "+79991234567"

    def test_create_contact_no_available_operator(self, client, sample_source):
        """Test creating contact when no operators available"""
        response = client.post("/api/contacts/", json={
            "source_id": sample_source.id,
            "phone": "+79991234567",
            "message": "Hello"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["operator_id"] is None  # No operator assigned

    def test_create_contact_source_not_found(self, client):
        """Test creating contact with non-existent source"""
        response = client.post("/api/contacts/", json={
            "source_id": 99999,
            "phone": "+79991234567"
        })
        assert response.status_code == 404

    def test_list_contacts(self, client, db_session, sample_source):
        """Test listing contacts"""
        lead = Lead(phone="+79991111111")
        db_session.add(lead)
        db_session.commit()
        
        contact = Contact(lead_id=lead.id, source_id=sample_source.id, status="active")
        db_session.add(contact)
        db_session.commit()

        response = client.get("/api/contacts/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_update_contact_status(self, client, db_session, sample_source):
        """Test updating contact status"""
        lead = Lead(phone="+79991111111")
        db_session.add(lead)
        db_session.commit()
        
        contact = Contact(lead_id=lead.id, source_id=sample_source.id, status="active")
        db_session.add(contact)
        db_session.commit()

        response = client.patch(f"/api/contacts/{contact.id}/status?status=closed")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "closed"

