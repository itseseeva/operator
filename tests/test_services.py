import pytest
from app.services import find_or_create_lead
from app.models import Lead


class TestFindOrCreateLead:
    def test_create_new_lead(self, db_session):
        """Test creating a new lead when none exists"""
        lead = find_or_create_lead(
            external_id="ext123",
            phone="+79991234567",
            email="test@example.com",
            name="Test Lead",
            db=db_session
        )
        
        assert lead.id is not None
        assert lead.external_id == "ext123"
        assert lead.phone == "+79991234567"
        assert lead.email == "test@example.com"
        assert lead.name == "Test Lead"

    def test_find_existing_by_external_id(self, db_session):
        """Test finding existing lead by external_id"""
        # Create existing lead
        existing = Lead(external_id="ext123", phone="+79991111111", name="Existing")
        db_session.add(existing)
        db_session.commit()

        # Find by external_id
        found = find_or_create_lead(
            external_id="ext123",
            phone="+79991234567",
            db=db_session
        )
        
        assert found.id == existing.id
        assert found.external_id == "ext123"

    def test_find_existing_by_phone(self, db_session):
        """Test finding existing lead by phone"""
        existing = Lead(phone="+79991234567", email="old@example.com")
        db_session.add(existing)
        db_session.commit()

        found = find_or_create_lead(
            phone="+79991234567",
            email="new@example.com",
            db=db_session
        )
        
        assert found.id == existing.id
        assert found.phone == "+79991234567"

    def test_find_existing_by_email(self, db_session):
        """Test finding existing lead by email"""
        existing = Lead(email="test@example.com", name="Old Name")
        db_session.add(existing)
        db_session.commit()

        found = find_or_create_lead(
            email="test@example.com",
            name="New Name",
            db=db_session
        )
        
        assert found.id == existing.id
        assert found.email == "test@example.com"
        assert found.name == "New Name"  # Should be updated

    def test_priority_external_id_over_phone(self, db_session):
        """Test that external_id has priority over phone"""
        # Create two leads - one with external_id, one with phone
        lead1 = Lead(external_id="ext123", phone="+79991111111")
        lead2 = Lead(phone="+79991234567")
        db_session.add_all([lead1, lead2])
        db_session.commit()

        # Search with both - should find by external_id first
        found = find_or_create_lead(
            external_id="ext123",
            phone="+79991234567",
            db=db_session
        )
        
        assert found.id == lead1.id
        assert found.external_id == "ext123"

    def test_update_lead_data(self, db_session):
        """Test updating lead data when found"""
        existing = Lead(phone="+79991234567", name="Old Name")
        db_session.add(existing)
        db_session.commit()

        found = find_or_create_lead(
            phone="+79991234567",
            email="new@example.com",
            name="New Name",
            db=db_session
        )
        
        assert found.id == existing.id
        assert found.email == "new@example.com"
        assert found.name == "New Name"

