#!/usr/bin/env python3
"""
Iris Model Test Suite - CI/CD Pipeline için
RandomForest Iris classification model testleri
"""

import os
import sys
import pytest
import tempfile

# Src dizinini path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from iris_model import IrisModel, get_model  # noqa: E402


class TestIrisModel:
    """Iris model temel testleri"""

    def test_model_creation(self):
        """Model oluşturma testi"""
        model = IrisModel()
        assert model is not None
        assert model.model is not None
        assert model.feature_names is not None
        assert model.target_names is not None

    def test_model_training_success(self):
        """Model training başarı testi"""
        model = IrisModel()
        
        # Training sonrası kontroller
        assert model.accuracy is not None
        assert model.accuracy > 0.8  # Minimum accuracy
        assert model.last_trained is not None
        assert model.model_version == "1.0.0"

    def test_model_predict_single_setosa(self):
        """Setosa prediction testi"""
        model = IrisModel()
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        result = model.predict(test_data)
        
        assert result is not None
        assert isinstance(result, dict)
        assert "prediction" in result
        assert "confidence" in result
        assert "class_id" in result
        assert "probabilities" in result
        
        # Setosa olmalı (tipik setosa özellikleri)
        assert result["prediction"] == "setosa"
        assert result["class_id"] == 0
        assert result["confidence"] > 0.5

    def test_model_predict_single_versicolor(self):
        """Versicolor prediction testi"""
        model = IrisModel()
        test_data = {
            "sepal_length": 7.0,
            "sepal_width": 3.2,
            "petal_length": 4.7,
            "petal_width": 1.4
        }
        
        result = model.predict(test_data)
        
        assert result["prediction"] == "versicolor"
        assert result["class_id"] == 1
        assert result["confidence"] > 0.5

    def test_model_predict_single_virginica(self):
        """Virginica prediction testi"""
        model = IrisModel()
        test_data = {
            "sepal_length": 6.3,
            "sepal_width": 3.3,
            "petal_length": 6.0,
            "petal_width": 2.5
        }
        
        result = model.predict(test_data)
        
        assert result["prediction"] == "virginica"
        assert result["class_id"] == 2
        assert result["confidence"] > 0.5

    def test_model_predict_missing_feature(self):
        """Eksik feature testi"""
        model = IrisModel()
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5
            # petal_length ve petal_width eksik
        }
        
        with pytest.raises(Exception) as exc_info:
            model.predict(test_data)
        
        assert "Missing feature" in str(exc_info.value)

    def test_model_predict_batch(self):
        """Batch prediction testi"""
        model = IrisModel()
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
        
        results = model.predict_batch(test_data)
        
        assert len(results) == 2
        assert all("prediction" in result for result in results)
        assert all("confidence" in result for result in results)

    def test_model_health_check(self):
        """Model sağlık kontrolü"""
        model = IrisModel()
        
        health = model.is_healthy()
        
        assert isinstance(health, bool)
        assert health is True  # Model sağlıklı olmalı

    def test_model_version(self):
        """Model version kontrolü"""
        model = IrisModel()
        
        version = model.get_version()
        
        assert version is not None
        assert isinstance(version, str)
        assert version == "1.0.0"

    def test_model_prediction_count(self):
        """Prediction count testi"""
        model = IrisModel()
        
        initial_count = model.get_prediction_count()
        
        # Bir prediction yap
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        model.predict(test_data)
        
        new_count = model.get_prediction_count()
        assert new_count == initial_count + 1

    def test_model_feature_importance(self):
        """Feature importance testi"""
        model = IrisModel()
        
        importance = model.get_feature_importance()
        
        assert isinstance(importance, dict)
        assert len(importance) == 4
        assert "sepal length (cm)" in importance
        assert "sepal width (cm)" in importance
        assert "petal length (cm)" in importance
        assert "petal width (cm)" in importance
        
        # Importance değerleri 0-1 arasında olmalı
        for feature, value in importance.items():
            assert 0 <= value <= 1

    def test_model_info(self):
        """Model info testi"""
        model = IrisModel()
        
        info = model.get_model_info()
        
        assert isinstance(info, dict)
        required_fields = [
            "model_type", "version", "accuracy", "last_trained",
            "prediction_count", "feature_names", "target_names", "is_healthy"
        ]
        
        for field in required_fields:
            assert field in info

    def test_model_save_load(self):
        """Model save/load testi"""
        model = IrisModel()
        
        # İlk prediction
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        original_result = model.predict(test_data)
        
        # Model'i kaydet
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as tmp_file:
            model_path = tmp_file.name
        
        try:
            model.save_model(model_path)
            
            # Yeni model oluştur ve yükle
            new_model = IrisModel()
            new_model.load_model(model_path)
            
            # Aynı prediction'ı yap
            new_result = new_model.predict(test_data)
            
            # Sonuçlar aynı olmalı
            assert new_result["prediction"] == original_result["prediction"]
            assert new_result["class_id"] == original_result["class_id"]
            
        finally:
            # Temp file'ı temizle
            if os.path.exists(model_path):
                os.unlink(model_path)


class TestModelSingleton:
    """Singleton model testi"""

    def test_singleton_instance(self):
        """Singleton pattern testi"""
        model1 = get_model()
        model2 = get_model()
        
        # Aynı instance olmalı
        assert model1 is model2

    def test_singleton_state_persistence(self):
        """Singleton state persistence testi"""
        model1 = get_model()
        initial_count = model1.get_prediction_count()
        
        # Prediction yap
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        model1.predict(test_data)
        
        # Başka bir reference al
        model2 = get_model()
        
        # Count artmış olmalı
        assert model2.get_prediction_count() == initial_count + 1


class TestModelEdgeCases:
    """Model edge case testleri"""

    def test_extreme_values(self):
        """Extreme değerler testi"""
        model = IrisModel()
        
        # Çok büyük değerler
        test_data = {
            "sepal_length": 7.9,  # Max değere yakın
            "sepal_width": 4.4,   # Max değere yakın
            "petal_length": 6.9,  # Max değere yakın
            "petal_width": 2.5    # Max değere yakın
        }
        
        result = model.predict(test_data)
        assert "prediction" in result
        assert result["confidence"] > 0

    def test_minimum_values(self):
        """Minimum değerler testi"""
        model = IrisModel()
        
        # Çok küçük değerler
        test_data = {
            "sepal_length": 4.3,  # Min değere yakın
            "sepal_width": 2.0,   # Min değere yakın
            "petal_length": 1.0,  # Min değere yakın
            "petal_width": 0.1    # Min değere yakın
        }
        
        result = model.predict(test_data)
        assert "prediction" in result
        assert result["confidence"] > 0

    def test_confidence_values(self):
        """Confidence değerleri testi"""
        model = IrisModel()
        
        # Tipik setosa (yüksek confidence beklenir)
        test_data = {
            "sepal_length": 5.1,
            "sepal_width": 3.5,
            "petal_length": 1.4,
            "petal_width": 0.2
        }
        
        result = model.predict(test_data)
        
        # Confidence kontrolleri
        assert 0 <= result["confidence"] <= 1
        assert result["confidence"] > 0.8  # Tipik setosa için yüksek confidence
        
        # Probabilities toplamı 1 olmalı
        prob_sum = sum(result["probabilities"].values())
        assert abs(prob_sum - 1.0) < 0.01  # Float precision için tolerance