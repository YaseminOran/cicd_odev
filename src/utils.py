#!/usr/bin/env python3
"""
Utility Functions - Iris Classification API için
Input validation, response formatting, logging utilities
"""

import logging
from datetime import datetime
from typing import Dict, Any, List, Union


def setup_logging() -> logging.Logger:
    """Logging konfigürasyonu"""
    logger = logging.getLogger("iris_api")
    logger.setLevel(logging.INFO)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger


def validate_iris_input(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Iris input verilerini validate et
    
    Args:
        data: Input dictionary
        
    Returns:
        {"valid": bool, "message": str, "errors": List}
    """
    try:
        errors = []
        
        # None check
        if data is None:
            return {
                "valid": False,
                "message": "Input data cannot be None",
                "errors": ["null_input"]
            }
        
        # Required fields
        required_fields = [
            "sepal_length", "sepal_width", 
            "petal_length", "petal_width"
        ]
        
        # Missing field check
        for field in required_fields:
            if field not in data:
                errors.append(f"missing_field_{field}")
        
        if errors:
            return {
                "valid": False,
                "message": f"Missing required fields: {', '.join([e.replace('missing_field_', '') for e in errors])}",
                "errors": errors
            }
        
        # Value validation
        for field in required_fields:
            value = data[field]
            
            # Type check
            if not isinstance(value, (int, float)):
                errors.append(f"invalid_type_{field}")
                continue
            
            # Range validation (biological limits for iris)
            ranges = {
                "sepal_length": (4.0, 8.0),
                "sepal_width": (2.0, 5.0),
                "petal_length": (1.0, 7.0),
                "petal_width": (0.1, 3.0)
            }
            
            min_val, max_val = ranges[field]
            if not (min_val <= value <= max_val):
                errors.append(f"out_of_range_{field}")
        
        if errors:
            return {
                "valid": False,
                "message": f"Validation errors: {', '.join(errors)}",
                "errors": errors
            }
        
        # Success
        return {
            "valid": True,
            "message": "Input validation successful",
            "errors": []
        }
        
    except Exception as e:
        return {
            "valid": False,
            "message": f"Validation error: {str(e)}",
            "errors": ["validation_exception"]
        }


def validate_batch_input(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Batch input validation"""
    try:
        if not isinstance(data, list):
            return {
                "valid": False,
                "message": "Input must be a list",
                "errors": ["invalid_type"]
            }
        
        if len(data) == 0:
            return {
                "valid": False,
                "message": "Input list cannot be empty",
                "errors": ["empty_list"]
            }
        
        if len(data) > 100:  # Batch size limit
            return {
                "valid": False,
                "message": "Batch size too large (max 100)",
                "errors": ["batch_too_large"]
            }
        
        # Validate each item
        all_errors = []
        for i, item in enumerate(data):
            validation = validate_iris_input(item)
            if not validation["valid"]:
                all_errors.append(f"item_{i}: {validation['message']}")
        
        if all_errors:
            return {
                "valid": False,
                "message": f"Batch validation failed: {'; '.join(all_errors)}",
                "errors": all_errors
            }
        
        return {
            "valid": True,
            "message": "Batch validation successful",
            "errors": []
        }
        
    except Exception as e:
        return {
            "valid": False,
            "message": f"Batch validation error: {str(e)}",
            "errors": ["batch_validation_exception"]
        }


def format_prediction_response(
    prediction_result: Dict[str, Any], 
    input_data: Dict[str, Any], 
    request_id: str = None
) -> Dict[str, Any]:
    """
    Prediction response'ını format et
    
    Args:
        prediction_result: Model prediction result
        input_data: Original input data
        request_id: Optional request ID
        
    Returns:
        Formatted response dictionary
    """
    try:
        response = {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "prediction": {
                "class": prediction_result["prediction"],
                "class_id": prediction_result["class_id"],
                "confidence": round(prediction_result["confidence"], 4),
                "probabilities": {
                    k: round(v, 4) 
                    for k, v in prediction_result["probabilities"].items()
                }
            },
            "input": input_data,
            "model_info": {
                "version": prediction_result["model_version"],
                "features_used": prediction_result["features_used"]
            }
        }
        
        if request_id:
            response["request_id"] = request_id
        
        return response
        
    except Exception as e:
        return {
            "status": "error",
            "timestamp": datetime.now().isoformat(),
            "message": f"Response formatting failed: {str(e)}",
            "input": input_data
        }


def format_batch_response(
    predictions: List[Dict[str, Any]], 
    input_data: List[Dict[str, Any]],
    request_id: str = None
) -> Dict[str, Any]:
    """Batch prediction response format"""
    try:
        formatted_predictions = []
        
        for i, (pred, inp) in enumerate(zip(predictions, input_data)):
            item_response = format_prediction_response(pred, inp)
            item_response["item_index"] = i
            formatted_predictions.append(item_response)
        
        response = {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "batch_size": len(predictions),
            "predictions": formatted_predictions
        }
        
        if request_id:
            response["request_id"] = request_id
        
        return response
        
    except Exception as e:
        return {
            "status": "error",
            "timestamp": datetime.now().isoformat(),
            "message": f"Batch response formatting failed: {str(e)}",
            "batch_size": len(input_data) if input_data else 0
        }


def format_error_response(
    error_message: str, 
    error_code: str = "general_error",
    input_data: Any = None
) -> Dict[str, Any]:
    """Error response format"""
    return {
        "status": "error",
        "timestamp": datetime.now().isoformat(),
        "error": {
            "message": error_message,
            "code": error_code
        },
        "input": input_data
    }


def get_sample_iris_data() -> List[Dict[str, Any]]:
    """Sample Iris data for testing"""
    return [
        {
            "name": "setosa_sample",
            "data": {
                "sepal_length": 5.1,
                "sepal_width": 3.5,
                "petal_length": 1.4,
                "petal_width": 0.2
            },
            "expected_class": "setosa"
        },
        {
            "name": "versicolor_sample", 
            "data": {
                "sepal_length": 7.0,
                "sepal_width": 3.2,
                "petal_length": 4.7,
                "petal_width": 1.4
            },
            "expected_class": "versicolor"
        },
        {
            "name": "virginica_sample",
            "data": {
                "sepal_length": 6.3,
                "sepal_width": 3.3,
                "petal_length": 6.0,
                "petal_width": 2.5
            },
            "expected_class": "virginica"
        }
    ]


def calculate_api_metrics(
    start_time: datetime,
    prediction_count: int,
    error_count: int = 0
) -> Dict[str, Any]:
    """API metrics hesapla"""
    try:
        current_time = datetime.now()
        uptime_seconds = (current_time - start_time).total_seconds()
        
        return {
            "uptime_seconds": round(uptime_seconds, 2),
            "uptime_minutes": round(uptime_seconds / 60, 2),
            "total_predictions": prediction_count,
            "total_errors": error_count,
            "success_rate": round(
                (prediction_count / max(prediction_count + error_count, 1)) * 100, 2
            ),
            "predictions_per_minute": round(
                prediction_count / max(uptime_seconds / 60, 1), 2
            )
        }
        
    except Exception as e:
        return {
            "error": f"Metrics calculation failed: {str(e)}",
            "uptime_seconds": 0,
            "total_predictions": prediction_count,
            "total_errors": error_count
        }