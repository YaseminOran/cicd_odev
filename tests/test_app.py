#!/usr/bin/env python3
"""
Flask App Test Suite - CI/CD Pipeline için
Iris Classification API endpoint testleri
"""

import json
import os
import sys

import pytest

# Src dizinini path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import app  # noqa: E402


@pytest.fixture
def client():
    """Test client fixture"""
    app.config["TESTING"] = True
    with app.test_client() as client:
        with app.app_context():
            yield client


class TestBasicEndpoints:
    """Temel endpoint testleri"""

    def test_home_endpoint(self, client):
        """Ana sayfa endpoint testi"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["service"] == "Iris Classification API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
        assert data["model"] == "RandomForestClassifier"
        assert "endpoints" in data

    def test_health_endpoint(self, client):
        """Health check endpoint testi"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["status"] in ["healthy", "unhealthy"]
        assert "checks" in data
        assert "model_info" in data
        assert data["checks"]["model_loaded"] is True
        assert data["checks"]["api_responsive"] is True

    def test_model_info_endpoint(self, client):
        """Model info endpoint testi"""
        response = client.get("/model/info")
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["status"] == "success"
        assert "model_info" in data
        assert data["model_info"]["model_type"] == "RandomForestClassifier"
        assert data["model_info"]["version"] == "1.0.0"
        assert "accuracy" in data["model_info"]

    def test_metrics_endpoint(self, client):
        """Metrics endpoint testi"""
        response = client.get("/metrics")
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["status"] == "success"
        assert "api_metrics" in data
        assert "model_metrics" in data
        assert "total_predictions" in data["api_metrics"]
        assert "uptime_seconds" in data["api_metrics"]

    def test_samples_endpoint(self, client):
        """Samples endpoint testi"""
        response = client.get("/samples")
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["status"] == "success"
        assert "samples" in data
        assert len(data["samples"]) == 3
        assert "usage" in data


class TestPredictionEndpoints:
    """Prediction endpoint testleri"""

    def test_predict_setosa(self, client):
        """Setosa prediction testi"""
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["status"] == "success"
        assert "prediction" in data
        assert "timestamp" in data
        assert "request_id" in data
        
        # Setosa olmalı
        assert data["prediction"]["class"] == "setosa"
        assert data["prediction"]["class_id"] == 0
        assert data["prediction"]["confidence"] > 0.5

    def test_predict_versicolor(self, client):
        """Versicolor prediction testi"""
        test_data = {
            "sepal_length": 7.0,
            "sepal_width": 3.2,
            "petal_length": 4.7,
            "petal_width": 1.4
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["prediction"]["class"] == "versicolor"
        assert data["prediction"]["class_id"] == 1

    def test_predict_virginica(self, client):
        """Virginica prediction testi"""
        test_data = {
            "sepal_length": 6.3,
            "sepal_width": 3.3,
            "petal_length": 6.0,
            "petal_width": 2.5
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["prediction"]["class"] == "virginica"
        assert data["prediction"]["class_id"] == 2

    def test_predict_missing_data(self, client):
        """Eksik veri ile prediction testi"""
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5
            # petal_length ve petal_width eksik
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        data = response.get_json()
        
        assert data["status"] == "error"
        assert "Missing required fields" in data["error"]["message"]

    def test_predict_invalid_range(self, client):
        """Geçersiz range ile prediction testi"""
        test_data = {
            "sepal_length": 15.0,  # Çok büyük değer
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        data = response.get_json()
        
        assert data["status"] == "error"
        assert "out_of_range" in data["error"]["message"]

    def test_predict_no_json(self, client):
        """JSON olmayan veri testi"""
        response = client.post("/predict")
        
        assert response.status_code == 400
        data = response.get_json()
        
        assert data["status"] == "error"
        assert data["error"]["code"] == "missing_json"

    def test_predict_invalid_json(self, client):
        """Geçersiz JSON testi"""
        response = client.post(
            "/predict",
            data="invalid json",
            content_type="application/json"
        )
        
        assert response.status_code == 400


class TestBatchPrediction:
    """Batch prediction testleri"""

    def test_predict_batch_valid(self, client):
        """Geçerli batch prediction testi"""
        test_data = [
            {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            },
            {
                "sepal_length": 7.0,
                "sepal_width": 3.2,
                "petal_length": 4.7,
                "petal_width": 1.4
            }
        ]
        
        response = client.post(
            "/predict/batch",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data["status"] == "success"
        assert data["batch_size"] == 2
        assert "predictions" in data
        assert len(data["predictions"]) == 2
        
        # İlk prediction setosa olmalı
        assert data["predictions"][0]["prediction"]["class"] == "setosa"
        # İkinci prediction versicolor olmalı
        assert data["predictions"][1]["prediction"]["class"] == "versicolor"

    def test_predict_batch_empty(self, client):
        """Boş batch testi"""
        test_data = []
        
        response = client.post(
            "/predict/batch",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        data = response.get_json()
        
        assert data["status"] == "error"
        assert "empty_list" in data["error"]["message"]

    def test_predict_batch_too_large(self, client):
        """Çok büyük batch testi"""
        # 101 adet item (limit 100)
        test_data = [
            {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            }
        ] * 101
        
        response = client.post(
            "/predict/batch",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        data = response.get_json()
        
        assert data["status"] == "error"
        assert "batch_too_large" in data["error"]["message"]


class TestErrorHandling:
    """Error handling testleri"""

    def test_404_endpoint(self, client):
        """404 error testi"""
        response = client.get("/nonexistent")
        
        assert response.status_code == 404
        data = response.get_json()
        
        assert data["status"] == "error"
        assert data["error"]["code"] == "not_found"
        assert "available_endpoints" in data

    def test_405_method_not_allowed(self, client):
        """405 error testi"""
        response = client.post("/health")  # GET only endpoint
        
        assert response.status_code == 405
        data = response.get_json()
        
        assert data["status"] == "error"
        assert data["error"]["code"] == "method_not_allowed"

    def test_predict_wrong_method(self, client):
        """Yanlış HTTP method testi"""
        response = client.get("/predict")  # POST only endpoint
        
        assert response.status_code == 405


class TestResponseFormats:
    """Response format testleri"""

    def test_prediction_response_structure(self, client):
        """Prediction response yapısı testi"""
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        data = response.get_json()
        
        # Required fields
        required_fields = ["status", "timestamp", "prediction", "input", "model_info", "request_id"]
        for field in required_fields:
            assert field in data
        
        # Prediction structure
        prediction = data["prediction"]
        prediction_fields = ["class", "class_id", "confidence", "probabilities"]
        for field in prediction_fields:
            assert field in prediction
        
        # Model info structure
        model_info = data["model_info"]
        assert "version" in model_info
        assert "features_used" in model_info

    def test_timestamp_format(self, client):
        """Timestamp format testi"""
        response = client.get("/health")
        data = response.get_json()
        
        # ISO format timestamp kontrolü
        timestamp = data["timestamp"]
        assert "T" in timestamp  # ISO format marker
        assert timestamp.endswith("Z") or "+" in timestamp or "-" in timestamp[-6:]

    def test_confidence_precision(self, client):
        """Confidence precision testi"""
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        data = response.get_json()
        
        # Confidence 4 decimal places
        confidence = data["prediction"]["confidence"]
        confidence_str = str(confidence)
        if "." in confidence_str:
            decimal_places = len(confidence_str.split(".")[1])
            assert decimal_places <= 4

    def test_probabilities_sum(self, client):
        """Probabilities toplamı testi"""
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        response = client.post(
            "/predict",
            data=json.dumps(test_data),
            content_type="application/json"
        )
        
        data = response.get_json()
        
        probabilities = data["prediction"]["probabilities"]
        prob_sum = sum(probabilities.values())
        
        # Toplamı 1.0 olmalı (float precision ile)
        assert abs(prob_sum - 1.0) < 0.01