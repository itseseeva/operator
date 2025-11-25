import pytest
from app.models import Operator, Source, SourceOperatorWeight, Contact
from app.distribution import (
    count_active_contacts,
    get_available_operators,
    select_operator_by_weights,
    assign_operator_to_contact
)


class TestCountActiveContacts:
    def test_count_active_contacts_no_contacts(self, db_session, sample_operator):
        """Test counting active contacts when operator has none"""
        count = count_active_contacts(sample_operator.id, db_session)
        assert count == 0

    def test_count_active_contacts_with_active(self, db_session, sample_operator, sample_source):
        """Test counting only active contacts"""
        # Create active contacts
        contact1 = Contact(
            lead_id=1,
            source_id=sample_source.id,
            operator_id=sample_operator.id,
            status="active"
        )
        contact2 = Contact(
            lead_id=2,
            source_id=sample_source.id,
            operator_id=sample_operator.id,
            status="active"
        )
        # Create closed contact (should not be counted)
        contact3 = Contact(
            lead_id=3,
            source_id=sample_source.id,
            operator_id=sample_operator.id,
            status="closed"
        )
        db_session.add_all([contact1, contact2, contact3])
        db_session.commit()

        count = count_active_contacts(sample_operator.id, db_session)
        assert count == 2


class TestGetAvailableOperators:
    def test_get_available_operators_active_and_under_limit(self, db_session, sample_operator, sample_source):
        """Test getting available operators who are active and under limit"""
        weight = SourceOperatorWeight(
            source_id=sample_source.id,
            operator_id=sample_operator.id,
            weight=10.0
        )
        db_session.add(weight)
        db_session.commit()

        available = get_available_operators(sample_source.id, db_session)
        assert len(available) == 1
        assert available[0][0].id == sample_operator.id
        assert available[0][1] == 10.0

    def test_get_available_operators_excludes_inactive(self, db_session, sample_source):
        """Test that inactive operators are excluded"""
        inactive_operator = Operator(
            name="Inactive",
            email="inactive@example.com",
            is_active=False,
            max_load=10
        )
        db_session.add(inactive_operator)
        db_session.commit()

        weight = SourceOperatorWeight(
            source_id=sample_source.id,
            operator_id=inactive_operator.id,
            weight=10.0
        )
        db_session.add(weight)
        db_session.commit()

        available = get_available_operators(sample_source.id, db_session)
        assert len(available) == 0

    def test_get_available_operators_excludes_overloaded(self, db_session, sample_operator, sample_source):
        """Test that operators who exceeded limit are excluded"""
        weight = SourceOperatorWeight(
            source_id=sample_source.id,
            operator_id=sample_operator.id,
            weight=10.0
        )
        db_session.add(weight)
        
        # Create lead
        from app.models import Lead
        lead = Lead(phone="+79991111111")
        db_session.add(lead)
        db_session.flush()  # Flush to get lead.id
        
        # Create contacts up to the limit
        contacts = []
        for i in range(sample_operator.max_load):
            contact = Contact(
                lead_id=lead.id,
                source_id=sample_source.id,
                operator_id=sample_operator.id,
                status="active"
            )
            contacts.append(contact)
        db_session.add_all(contacts)
        db_session.commit()

        available = get_available_operators(sample_source.id, db_session)
        assert len(available) == 0

    def test_get_available_operators_multiple_operators(self, db_session, sample_source):
        """Test getting multiple available operators"""
        op1 = Operator(name="Op1", email="op1@test.com", is_active=True, max_load=10)
        op2 = Operator(name="Op2", email="op2@test.com", is_active=True, max_load=10)
        db_session.add_all([op1, op2])
        db_session.commit()

        weight1 = SourceOperatorWeight(source_id=sample_source.id, operator_id=op1.id, weight=10.0)
        weight2 = SourceOperatorWeight(source_id=sample_source.id, operator_id=op2.id, weight=20.0)
        db_session.add_all([weight1, weight2])
        db_session.commit()

        available = get_available_operators(sample_source.id, db_session)
        assert len(available) == 2


class TestSelectOperatorByWeights:
    def test_select_operator_single(self):
        """Test selecting from single operator"""
        operator = Operator(id=1, name="Op1", email="op1@test.com")
        available = [(operator, 10.0)]
        selected = select_operator_by_weights(available)
        assert selected.id == operator.id

    def test_select_operator_multiple(self):
        """Test probabilistic selection from multiple operators"""
        op1 = Operator(id=1, name="Op1", email="op1@test.com")
        op2 = Operator(id=2, name="Op2", email="op2@test.com")
        available = [(op1, 10.0), (op2, 30.0)]
        
        # Run multiple times to check probabilistic behavior
        results = []
        for _ in range(100):
            selected = select_operator_by_weights(available)
            results.append(selected.id)
        
        # Should select both operators at some point
        assert 1 in results
        assert 2 in results

    def test_select_operator_empty_list(self):
        """Test selecting from empty list returns None"""
        selected = select_operator_by_weights([])
        assert selected is None


class TestAssignOperatorToContact:
    def test_assign_operator_success(self, db_session, sample_operator, sample_source):
        """Test successful assignment of operator"""
        weight = SourceOperatorWeight(
            source_id=sample_source.id,
            operator_id=sample_operator.id,
            weight=10.0
        )
        db_session.add(weight)
        db_session.commit()

        assigned = assign_operator_to_contact(sample_source.id, db_session)
        assert assigned is not None
        assert assigned.id == sample_operator.id

    def test_assign_operator_no_available(self, db_session, sample_source):
        """Test assignment when no operators are available"""
        assigned = assign_operator_to_contact(sample_source.id, db_session)
        assert assigned is None

