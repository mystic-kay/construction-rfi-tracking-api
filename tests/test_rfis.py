import pytest
from fastapi import status
from app.models.project import Project


@pytest.fixture
def test_project(db, test_user):
    """Create a test project."""
    project = Project(
        name="Test Project",
        project_number="TEST-001",
        description="A test project",
        location="Test Location",
        created_by=test_user.id,
        is_active=True
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def test_create_rfi(client, test_user, test_project, auth_token, admin_user):
    """Test creating an RFI."""
    response = client.post(
        "/api/v1/rfis/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "project_id": test_project.id,
            "subject": "Test RFI Subject",
            "question": "This is a test question for the RFI",
            "specification_section": "03-30-00",
            "drawing_reference": "A-101",
            "assigned_to": admin_user.id,
            "priority": "high",
            "cost_impact": False,
            "schedule_impact": True
        }
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["subject"] == "Test RFI Subject"
    assert data["status"] == "open"
    assert "rfi_number" in data
    assert data["project_id"] == test_project.id


def test_list_rfis(client, test_user, test_project, auth_token):
    """Test listing RFIs."""
    # Create an RFI first
    client.post(
        "/api/v1/rfis/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "project_id": test_project.id,
            "subject": "Test RFI",
            "question": "Test question",
            "priority": "normal"
        }
    )
    
    # List RFIs
    response = client.get(
        "/api/v1/rfis/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert len(data) > 0
    assert data[0]["subject"] == "Test RFI"


def test_get_rfi_by_id(client, test_user, test_project, auth_token):
    """Test getting a specific RFI."""
    # Create an RFI
    create_response = client.post(
        "/api/v1/rfis/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "project_id": test_project.id,
            "subject": "Specific RFI",
            "question": "Specific question",
            "priority": "normal"
        }
    )
    rfi_id = create_response.json()["id"]
    
    # Get the RFI
    response = client.get(
        f"/api/v1/rfis/{rfi_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == rfi_id
    assert data["subject"] == "Specific RFI"


def test_update_rfi(client, test_user, test_project, auth_token):
    """Test updating an RFI."""
    # Create an RFI
    create_response = client.post(
        "/api/v1/rfis/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "project_id": test_project.id,
            "subject": "Original Subject",
            "question": "Original question",
            "priority": "normal"
        }
    )
    rfi_id = create_response.json()["id"]
    
    # Update the RFI
    response = client.put(
        f"/api/v1/rfis/{rfi_id}",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "subject": "Updated Subject",
            "priority": "high"
        }
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["subject"] == "Updated Subject"
    assert data["priority"] == "high"


def test_get_rfi_metrics(client, test_user, test_project, auth_token):
    """Test getting RFI metrics."""
    # Create some RFIs
    for i in range(3):
        client.post(
            "/api/v1/rfis/",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "project_id": test_project.id,
                "subject": f"RFI {i}",
                "question": f"Question {i}",
                "priority": "normal"
            }
        )
    
    # Get metrics
    response = client.get(
        "/api/v1/rfis/metrics",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total_rfis"] == 3
    assert data["open_rfis"] == 3


def test_add_rfi_response(client, test_user, test_project, auth_token):
    """Test adding a response to an RFI."""
    # Create an RFI
    create_response = client.post(
        "/api/v1/rfis/",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "project_id": test_project.id,
            "subject": "RFI with Response",
            "question": "Question needing response",
            "priority": "normal"
        }
    )
    rfi_id = create_response.json()["id"]
    
    # Add response
    response = client.post(
        f"/api/v1/rfis/{rfi_id}/responses",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "response_text": "This is a test response",
            "is_official_response": True
        }
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["response_text"] == "This is a test response"
    assert data["is_official_response"] == True


def test_create_rfi_unauthorized(client):
    """Test creating RFI without authentication."""
    response = client.post(
        "/api/v1/rfis/",
        json={
            "project_id": 1,
            "subject": "Test",
            "question": "Test question"
        }
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
