"""
Tests for metrics endpoints
"""

import pytest
from fastapi import status
from datetime import datetime, timedelta, timezone
from app.models.ct_scan import CTScan


def test_get_statistics(client, auth_headers, test_user, test_patient):
    """Test getting general statistics"""
    response = client.get(
        "/api/v1/metrics/statistics",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "success"
    assert "total_scans" in data
    assert "analyzed_scans" in data
    assert "pending_scans" in data


def test_get_statistics_unauthorized(client):
    """Test getting statistics without authentication"""
    response = client.get("/api/v1/metrics/statistics")
    # FastAPI returns 403 Forbidden when credentials are missing/invalid
    assert response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)


def test_get_model_performance_empty(client, auth_headers):
    """Test getting model performance with no scans"""
    response = client.get(
        "/api/v1/metrics/model-performance",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "success"
    assert data["total_scans"] == 0


def test_get_model_performance_with_time_range(client, auth_headers, db, test_user, test_patient):
    """Test getting model performance with time range filter"""
    # Create a test scan with prediction
    scan = CTScan(
        patient_id=test_patient.id,
        user_id=test_user.id,
        filename="test_scan.jpg",
        file_path="/fake/path/test_scan.jpg",
        prediction="Normal",
        confidence=0.95,
        model_used="ResNet50_advanced_best_tf215",
        analysis_time=datetime.now(timezone.utc)
    )
    db.add(scan)
    db.commit()
    
    response = client.get(
        "/api/v1/metrics/model-performance?time_range=30",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "success"
    assert data["total_scans"] >= 1


def test_compare_models_empty(client, auth_headers):
    """Test model comparison with no data"""
    response = client.get(
        "/api/v1/metrics/model-comparison",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "success"


def test_compare_models_with_data(client, auth_headers, db, test_user, test_patient):
    """Test model comparison with multiple models"""
    # Create scans with different models
    for i, model in enumerate(["ResNet50_advanced_best_tf215", "EfficientNetB0_advanced_best_tf215"]):
        scan = CTScan(
            patient_id=test_patient.id,
            user_id=test_user.id,
            filename=f"test_scan_{i}.jpg",
            file_path=f"/fake/path/test_scan_{i}.jpg",
            prediction="Normal",
            confidence=0.9,
            model_used=model,
            analysis_time=datetime.now(timezone.utc)
        )
        db.add(scan)
    db.commit()
    
    response = client.get(
        "/api/v1/metrics/model-comparison",
        headers=auth_headers
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "success"
    assert len(data["comparison"]) >= 2

