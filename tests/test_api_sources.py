import pytest
from fastapi.testclient import TestClient


class TestSourcesAPI:
    def test_create_source(self, client):
        """Test creating a new source"""
        response = client.post("/api/sources/", json={
            "name": "Telegram Bot",
            "description": "Bot in Telegram"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Telegram Bot"
        assert data["description"] == "Bot in Telegram"
        assert "id" in data

    def test_create_source_duplicate_name(self, client):
        """Test creating source with duplicate name fails"""
        client.post("/api/sources/", json={
            "name": "Test Source",
            "description": "First"
        })
        
        response = client.post("/api/sources/", json={
            "name": "Test Source",
            "description": "Second"
        })
        assert response.status_code == 400

    def test_list_sources(self, client, sample_source):
        """Test listing sources"""
        response = client.get("/api/sources/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_add_operator_to_source(self, client, sample_operator, sample_source):
        """Test adding operator to source with weight"""
        response = client.post(
            f"/api/sources/{sample_source.id}/operators",
            json={
                "operator_id": sample_operator.id,
                "weight": 25.0
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert data["source_id"] == sample_source.id
        assert data["operator_id"] == sample_operator.id
        assert data["weight"] == 25.0

    def test_get_source_operators(self, client, sample_operator, sample_source, sample_operator_weight):
        """Test getting operators for a source"""
        response = client.get(f"/api/sources/{sample_source.id}/operators")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_update_operator_weight(self, client, sample_operator, sample_source, sample_operator_weight):
        """Test updating operator weight for source"""
        response = client.patch(
            f"/api/sources/{sample_source.id}/operators/{sample_operator.id}",
            json={"weight": 50.0}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["weight"] == 50.0

