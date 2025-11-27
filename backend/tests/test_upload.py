"""
Tests for upload endpoint
"""

import pytest
from fastapi import status


def test_upload_scan_success(client, auth_headers, test_patient, sample_image_file):
    """Test successful scan upload"""
    response = client.post(
        "/api/v1/upload",
        headers=auth_headers,
        files={"file": ("test_scan.png", sample_image_file, "image/png")},
        data={"patient_id": test_patient.id}
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["id"] is not None
    assert data["filename"] == "test_scan.png"
    assert data["patient_id"] == test_patient.id


def test_upload_scan_without_patient_id(client, auth_headers, test_user, sample_image_file):
    """Test upload without patient_id (should auto-create patient)"""
    response = client.post(
        "/api/v1/upload",
        headers=auth_headers,
        files={"file": ("test_scan.png", sample_image_file, "image/png")}
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["id"] is not None
    assert data["patient_id"] is not None


def test_upload_scan_unauthorized(client, sample_image_file):
    """Test upload without authentication"""
    response = client.post(
        "/api/v1/upload",
        files={"file": ("test_scan.png", sample_image_file, "image/png")}
    )
    
    # FastAPI returns 403 Forbidden when credentials are missing/invalid
    assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)


def test_upload_invalid_file_type(client, auth_headers, test_patient):
    """Test upload with invalid file type"""
    response = client.post(
        "/api/v1/upload",
        headers=auth_headers,
        files={"file": ("test.txt", b"not an image", "text/plain")},
        data={"patient_id": test_patient.id}
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "invalid file type" in response.json()["detail"].lower()


def test_upload_nonexistent_patient(client, auth_headers, sample_image_file):
    """Test upload with non-existent patient ID"""
    response = client.post(
        "/api/v1/upload",
        headers=auth_headers,
        files={"file": ("test_scan.png", sample_image_file, "image/png")},
        data={"patient_id": 99999}  # Non-existent patient
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert "patient not found" in response.json()["detail"].lower()

