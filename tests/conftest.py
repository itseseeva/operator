import pytest
import tempfile
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.models import Operator, Source, SourceOperatorWeight, Lead, Contact
from main import app

# Global engine variable that will be created per test
_engine = None
TestingSessionLocal = None


def create_test_engine():
    """Create a temporary file-based database for testing"""
    fd, test_db_file = tempfile.mkstemp(suffix='.db', dir=os.path.dirname(__file__))
    os.close(fd)
    db_url = f"sqlite:///{test_db_file}"
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False}
    )
    return engine, test_db_file


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    global _engine, TestingSessionLocal
    
    # Create a new engine and session factory for this test
    _engine, test_db_file = create_test_engine()
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)
    
    # Create all tables
    Base.metadata.create_all(bind=_engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
        # Clean up: drop tables and remove file
        Base.metadata.drop_all(bind=_engine)
        _engine.dispose()
        if os.path.exists(test_db_file):
            os.remove(test_db_file)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override"""
    # Tables are already created in db_session fixture
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_operator(db_session):
    """Create a sample operator for testing"""
    operator = Operator(
        name="Test Operator",
        email="test@example.com",
        is_active=True,
        max_load=10
    )
    db_session.add(operator)
    db_session.commit()
    db_session.refresh(operator)
    return operator


@pytest.fixture
def sample_source(db_session):
    """Create a sample source for testing"""
    source = Source(
        name="Test Source",
        description="Test description"
    )
    db_session.add(source)
    db_session.commit()
    db_session.refresh(source)
    return source


@pytest.fixture
def sample_operator_weight(db_session, sample_operator, sample_source):
    """Create a sample operator weight for testing"""
    weight = SourceOperatorWeight(
        source_id=sample_source.id,
        operator_id=sample_operator.id,
        weight=10.0
    )
    db_session.add(weight)
    db_session.commit()
    db_session.refresh(weight)
    return weight


@pytest.fixture
def sample_lead(db_session):
    """Create a sample lead for testing"""
    lead = Lead(
        external_id="ext123",
        phone="+79991234567",
        email="lead@example.com",
        name="Test Lead"
    )
    db_session.add(lead)
    db_session.commit()
    db_session.refresh(lead)
    return lead

