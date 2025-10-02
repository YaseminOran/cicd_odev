#!/usr/bin/env python3
"""
Iris Classification Model - CI/CD Demo için
Iris dataset üzerinde classification model
"""

import pickle
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from typing import Dict, List, Any, Tuple


class IrisModel:
    """Iris flower classification model"""
    
    def __init__(self):
        self.model = None
        self.feature_names = None
        self.target_names = None
        self.model_version = "1.0.0"
        self.prediction_count = 0
        self.last_trained = None
        self.accuracy = None
        
        # Model otomatik train et
        self._train_model()
    
    def _train_model(self) -> None:
        """Model'i train et"""
        try:
            # Iris dataset yükle
            iris = load_iris()
            X, y = iris.data, iris.target
            
            # Feature ve target isimlerini sakla
            self.feature_names = iris.feature_names
            self.target_names = iris.target_names.tolist()
            
            # Train/test split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Model train et
            self.model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=5
            )
            self.model.fit(X_train, y_train)
            
            # Accuracy hesapla
            y_pred = self.model.predict(X_test)
            self.accuracy = accuracy_score(y_test, y_pred)
            self.last_trained = datetime.now().isoformat()
            
        except Exception as e:
            raise Exception(f"Model training failed: {str(e)}")
    
    def predict(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Iris flower prediction yap
        
        Args:
            input_data: {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            }
        
        Returns:
            Dict with prediction results
        """
        try:
            if self.model is None:
                raise Exception("Model not trained")
            
            # Input validation
            required_features = [
                "sepal_length", "sepal_width", 
                "petal_length", "petal_width"
            ]
            
            for feature in required_features:
                if feature not in input_data:
                    raise ValueError(f"Missing feature: {feature}")
            
            # Feature vector oluştur
            features = np.array([[
                input_data["sepal_length"],
                input_data["sepal_width"],
                input_data["petal_length"],
                input_data["petal_width"]
            ]])
            
            # Prediction
            prediction = self.model.predict(features)[0]
            probabilities = self.model.predict_proba(features)[0]
            
            # Confidence (en yüksek probability)
            confidence = float(np.max(probabilities))
            
            # Class name
            predicted_class = self.target_names[prediction]
            
            # Prediction count artır
            self.prediction_count += 1
            
            return {
                "prediction": predicted_class,
                "class_id": int(prediction),
                "confidence": confidence,
                "probabilities": {
                    self.target_names[i]: float(prob) 
                    for i, prob in enumerate(probabilities)
                },
                "model_version": self.model_version,
                "features_used": required_features
            }
            
        except Exception as e:
            raise Exception(f"Prediction failed: {str(e)}")
    
    def predict_batch(self, input_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Birden fazla sample için prediction"""
        try:
            results = []
            for input_data in input_list:
                result = self.predict(input_data)
                results.append(result)
            return results
        except Exception as e:
            raise Exception(f"Batch prediction failed: {str(e)}")
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Feature importance döndür"""
        if self.model is None:
            raise Exception("Model not trained")
        
        importance = self.model.feature_importances_
        return {
            self.feature_names[i]: float(importance[i]) 
            for i in range(len(self.feature_names))
        }
    
    def is_healthy(self) -> bool:
        """Model sağlık durumu"""
        try:
            if self.model is None:
                return False
            
            # Test prediction
            test_input = {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            }
            result = self.predict(test_input)
            
            # Basic validations
            return (
                "prediction" in result and
                "confidence" in result and
                result["confidence"] > 0 and
                self.accuracy is not None and
                self.accuracy > 0.8  # Minimum accuracy requirement
            )
            
        except Exception:
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """Model hakkında bilgi"""
        return {
            "model_type": "RandomForestClassifier",
            "version": self.model_version,
            "accuracy": self.accuracy,
            "last_trained": self.last_trained,
            "prediction_count": self.prediction_count,
            "feature_names": self.feature_names,
            "target_names": self.target_names,
            "is_healthy": self.is_healthy()
        }
    
    def get_version(self) -> str:
        """Model version"""
        return self.model_version
    
    def get_prediction_count(self) -> int:
        """Prediction sayısı"""
        return self.prediction_count
    
    def save_model(self, filepath: str) -> None:
        """Model'i dosyaya kaydet"""
        try:
            model_data = {
                "model": self.model,
                "feature_names": self.feature_names,
                "target_names": self.target_names,
                "model_version": self.model_version,
                "accuracy": self.accuracy,
                "last_trained": self.last_trained
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(model_data, f)
                
        except Exception as e:
            raise Exception(f"Model save failed: {str(e)}")
    
    def load_model(self, filepath: str) -> None:
        """Model'i dosyadan yükle"""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data["model"]
            self.feature_names = model_data["feature_names"]
            self.target_names = model_data["target_names"]
            self.model_version = model_data["model_version"]
            self.accuracy = model_data["accuracy"]
            self.last_trained = model_data["last_trained"]
            
        except Exception as e:
            raise Exception(f"Model load failed: {str(e)}")


# Global model instance
_model_instance = None

def get_model() -> IrisModel:
    """Singleton model instance"""
    global _model_instance
    if _model_instance is None:
        _model_instance = IrisModel()
    return _model_instance