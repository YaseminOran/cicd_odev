#!/usr/bin/env python3
"""
Utils Test Suite - CI/CD Pipeline için
Input validation, response formatting testleri
"""

import os
import sys
from datetime import datetime

# Src dizinini path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from utils import (  # noqa: E402
    validate_iris_input, validate_batch_input,
    format_prediction_response, format_batch_response, format_error_response,
    get_sample_iris_data, calculate_api_metrics
)


class TestInputValidation:
    """Input validation testleri"""

    def test_validate_valid_iris_input(self):
        """Geçerli iris input testi"""
        valid_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        result = validate_iris_input(valid_data)
        
        assert result["valid"] is True
        assert "message" in result
        assert result["errors"] == []

    def test_validate_missing_fields(self):
        """Eksik field testleri"""
        invalid_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5
            # petal_length ve petal_width eksik
        }
        
        result = validate_iris_input(invalid_data)
        
        assert result["valid"] is False
        assert "Missing required fields" in result["message"]
        assert len(result["errors"]) == 2

    def test_validate_out_of_range_values(self):
        """Range dışı değer testleri"""
        # Sepal length çok büyük
        invalid_data = {
            "sepal_length": 10.0,  # Max 8.0
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        result = validate_iris_input(invalid_data)
        
        assert result["valid"] is False
        assert "out_of_range_sepal_length" in result["errors"]

    def test_validate_invalid_types(self):
        """Geçersiz tip testleri"""
        invalid_data = {
            "sepal_length": "5.1",  # String instead of number
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        result = validate_iris_input(invalid_data)
        
        assert result["valid"] is False
        assert "invalid_type_sepal_length" in result["errors"]

    def test_validate_none_input(self):
        """None input testi"""
        result = validate_iris_input(None)
        
        assert result["valid"] is False
        assert "Input data cannot be None" in result["message"]

    def test_validate_all_edge_cases(self):
        """Tüm edge case'ler"""
        test_cases = [
            # Minimum valid values
            {
                "sepal_length": 4.0,
                "sepal_width": 2.0,
                "petal_length": 1.0,
                "petal_width": 0.1
            },
            # Maximum valid values
            {
                "sepal_length": 8.0,
                "sepal_width": 5.0,
                "petal_length": 7.0,
                "petal_width": 3.0
            }
        ]
        
        for test_data in test_cases:
            result = validate_iris_input(test_data)
            assert result["valid"] is True


class TestBatchValidation:
    """Batch input validation testleri"""

    def test_validate_valid_batch(self):
        """Geçerli batch testi"""
        valid_batch = [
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
        
        result = validate_batch_input(valid_batch)
        
        assert result["valid"] is True
        assert result["errors"] == []

    def test_validate_empty_batch(self):
        """Boş batch testi"""
        result = validate_batch_input([])
        
        assert result["valid"] is False
        assert "empty_list" in result["errors"]

    def test_validate_non_list_input(self):
        """List olmayan input testi"""
        result = validate_batch_input({"not": "a_list"})
        
        assert result["valid"] is False
        assert "invalid_type" in result["errors"]

    def test_validate_batch_too_large(self):
        """Çok büyük batch testi"""
        large_batch = [
            {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            }
        ] * 101  # 101 items (limit 100)
        
        result = validate_batch_input(large_batch)
        
        assert result["valid"] is False
        assert "batch_too_large" in result["errors"]

    def test_validate_batch_with_invalid_items(self):
        """Geçersiz item'ları olan batch"""
        mixed_batch = [
            {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            },
            {
                "sepal_length": "invalid",  # Invalid type
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            }
        ]
        
        result = validate_batch_input(mixed_batch)
        
        assert result["valid"] is False
        assert "item_1" in result["message"]


class TestResponseFormatting:
    """Response formatting testleri"""

    def test_format_prediction_response(self):
        """Prediction response formatting"""
        prediction_result = {
            "prediction": "setosa",
            "class_id": 0,
            "confidence": 0.95,
            "probabilities": {
                "setosa": 0.95,
                "versicolor": 0.03,
                "virginica": 0.02
            },
            "model_version": "1.0.0",
            "features_used": ["sepal_length", "sepal_width", "petal_length", "petal_width"]
        }
        
        input_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        result = format_prediction_response(prediction_result, input_data, "test-123")
        
        assert result["status"] == "success"
        assert "timestamp" in result
        assert result["request_id"] == "test-123"
        assert result["prediction"]["class"] == "setosa"
        assert result["prediction"]["confidence"] == 0.95
        assert result["input"] == input_data

    def test_format_batch_response(self):
        """Batch response formatting"""
        predictions = [
            {
                "prediction": "setosa",
                "class_id": 0,
                "confidence": 0.95,
                "probabilities": {"setosa": 0.95, "versicolor": 0.03, "virginica": 0.02},
                "model_version": "1.0.0",
                "features_used": ["sepal_length", "sepal_width", "petal_length", "petal_width"]
            }
        ]
        
        input_data = [
            {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            }
        ]
        
        result = format_batch_response(predictions, input_data, "batch-123")
        
        assert result["status"] == "success"
        assert result["batch_size"] == 1
        assert result["request_id"] == "batch-123"
        assert len(result["predictions"]) == 1
        assert result["predictions"][0]["item_index"] == 0

    def test_format_error_response(self):
        """Error response formatting"""
        result = format_error_response(
            "Test error message", 
            "test_error_code",
            {"test": "input"}
        )
        
        assert result["status"] == "error"
        assert "timestamp" in result
        assert result["error"]["message"] == "Test error message"
        assert result["error"]["code"] == "test_error_code"
        assert result["input"] == {"test": "input"}


class TestSampleData:
    """Sample data testleri"""

    def test_get_sample_iris_data(self):
        """Sample data doğruluğu"""
        samples = get_sample_iris_data()
        
        assert isinstance(samples, list)
        assert len(samples) == 3  # setosa, versicolor, virginica
        
        for sample in samples:
            assert "name" in sample
            assert "data" in sample
            assert "expected_class" in sample
            
            # Data validation
            data = sample["data"]
            assert "sepal_length" in data
            assert "sepal_width" in data
            assert "petal_length" in data
            assert "petal_width" in data
            
            # Values should be valid
            validation = validate_iris_input(data)
            assert validation["valid"] is True

    def test_sample_data_classes(self):
        """Sample data class kontrolü"""
        samples = get_sample_iris_data()
        expected_classes = ["setosa", "versicolor", "virginica"]
        
        actual_classes = [sample["expected_class"] for sample in samples]
        
        for expected_class in expected_classes:
            assert expected_class in actual_classes


class TestMetricsCalculation:
    """Metrics calculation testleri"""

    def test_calculate_api_metrics(self):
        """API metrics hesaplama"""
        start_time = datetime.now()
        
        metrics = calculate_api_metrics(start_time, 100, 5)
        
        assert "uptime_seconds" in metrics
        assert "uptime_minutes" in metrics
        assert "total_predictions" in metrics
        assert "total_errors" in metrics
        assert "success_rate" in metrics
        assert "predictions_per_minute" in metrics
        
        assert metrics["total_predictions"] == 100
        assert metrics["total_errors"] == 5
        assert metrics["success_rate"] == 95.24  # 100/(100+5) * 100

    def test_calculate_metrics_zero_errors(self):
        """Hatasız metrics hesaplama"""
        start_time = datetime.now()
        
        metrics = calculate_api_metrics(start_time, 50, 0)
        
        assert metrics["success_rate"] == 100.0
        assert metrics["total_errors"] == 0

    def test_calculate_metrics_zero_predictions(self):
        """Prediction olmayan metrics"""
        start_time = datetime.now()
        
        metrics = calculate_api_metrics(start_time, 0, 2)
        
        assert metrics["success_rate"] == 0.0
        assert metrics["total_predictions"] == 0
        assert metrics["total_errors"] == 2


class TestValidationEdgeCases:
    """Validation edge case'leri"""

    def test_boundary_values(self):
        """Sınır değerler testi"""
        # Tam sınır değerleri
        boundary_cases = [
            {
                "sepal_length": 4.0,  # Minimum
                "sepal_width": 2.0,   # Minimum
                "petal_length": 1.0,  # Minimum
                "petal_width": 0.1    # Minimum
            },
            {
                "sepal_length": 8.0,  # Maximum
                "sepal_width": 5.0,   # Maximum
                "petal_length": 7.0,  # Maximum
                "petal_width": 3.0    # Maximum
            }
        ]
        
        for case in boundary_cases:
            result = validate_iris_input(case)
            assert result["valid"] is True

    def test_just_outside_boundaries(self):
        """Sınır dışı değerler"""
        outside_cases = [
            {
                "sepal_length": 3.9,  # Just below minimum
                "sepal_width": 2.0,
                "petal_length": 1.0,
                "petal_width": 0.1
            },
            {
                "sepal_length": 8.1,  # Just above maximum
                "sepal_width": 5.0,
                "petal_length": 7.0,
                "petal_width": 3.0
            }
        ]
        
        for case in outside_cases:
            result = validate_iris_input(case)
            assert result["valid"] is False