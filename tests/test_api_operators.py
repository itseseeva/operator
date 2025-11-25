import pytest
from fastapi.testclient import TestClient


class TestOperatorsAPI:
    def test_create_operator(self, client):
        """Test creating a new operator"""
        response = client.post("/api/operators/", json={
            "name": "John Doe",
            "email": "john@example.com",
            "is_active": True,
            "max_load": 10
        })
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["is_active"] is True
        assert data["max_load"] == 10
        assert "id" in data

    def test_create_operator_duplicate_email(self, client):
        """Test creating operator with duplicate email fails"""
        client.post("/api/operators/", json={
            "name": "John Doe",
            "email": "john@example.com",
            "is_active": True,
            "max_load": 10
        })
        
        response = client.post("/api/operators/", json={
            "name": "Jane Doe",
            "email": "john@example.com",
            "is_active": True,
            "max_load": 15
        })
        assert response.status_code == 400

    def test_list_operators(self, client, sample_operator):
        """Test listing operators"""
        response = client.get("/api/operators/")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_operator(self, client, sample_operator):
        """Test getting operator by ID"""
        response = client.get(f"/api/operators/{sample_operator.id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_operator.id
        assert data["email"] == sample_operator.email

    def test_get_operator_not_found(self, client):
        """Test getting non-existent operator"""
        response = client.get("/api/operators/99999")
        assert response.status_code == 404

    def test_update_operator(self, client, sample_operator):
        """Test updating operator"""
        response = client.patch(f"/api/operators/{sample_operator.id}", json={
            "is_active": False,
            "max_load": 20
        })
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is False
        assert data["max_load"] == 20

    def test_delete_operator(self, client, sample_operator):
        """Test deleting operator"""
        response = client.delete(f"/api/operators/{sample_operator.id}")
        assert response.status_code == 204
        
        # Verify it's deleted
        response = client.get(f"/api/operators/{sample_operator.id}")
        assert response.status_code == 404

