#!/usr/bin/env python3
"""
Iris Classification API - Flask Web Service
CI/CD Demo için Iris flower classification service
"""

import os
import uuid
from datetime import datetime
from flask import Flask, request, jsonify
from iris_model import get_model
from utils import (
    validate_iris_input, validate_batch_input,
    format_prediction_response, format_batch_response, format_error_response,
    get_sample_iris_data, calculate_api_metrics, setup_logging
)

# Flask app setup
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Global variables
start_time = datetime.now()
total_predictions = 0
total_errors = 0
logger = setup_logging()

@app.route('/', methods=['GET'])
def home():
    """Ana sayfa endpoint"""
    try:
        return jsonify({
            "service": "Iris Classification API",
            "version": "1.0.0",
            "status": "running",
            "description": "Machine Learning API for Iris flower classification",
            "endpoints": {
                "health": "/health",
                "predict": "/predict (POST)",
                "predict_batch": "/predict/batch (POST)",
                "model_info": "/model/info",
                "metrics": "/metrics",
                "samples": "/samples"
            },
            "model": "RandomForestClassifier",
            "dataset": "Iris flower dataset"
        })
    except Exception as e:
        logger.error(f"Home endpoint error: {str(e)}")
        return jsonify(format_error_response(str(e), "home_error")), 500


@app.route('/health', methods=['GET'])
def health():
    """Sağlık kontrolü endpoint"""
    try:
        model = get_model()
        model_healthy = model.is_healthy()
        
        health_status = {
            "status": "healthy" if model_healthy else "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "checks": {
                "model_loaded": model.model is not None,
                "model_healthy": model_healthy,
                "api_responsive": True
            },
            "model_info": {
                "version": model.get_version(),
                "accuracy": model.accuracy,
                "last_trained": model.last_trained
            }
        }
        
        status_code = 200 if model_healthy else 503
        return jsonify(health_status), status_code
        
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        return jsonify({
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "error": str(e)
        }), 503


@app.route('/predict', methods=['POST'])
def predict():
    """Single prediction endpoint"""
    global total_predictions, total_errors
    request_id = str(uuid.uuid4())
    
    try:
        # Input validation
        if not request.json:
            total_errors += 1
            return jsonify(format_error_response(
                "No JSON data provided", "missing_json"
            )), 400
        
        input_data = request.json
        
        # Validate input
        validation = validate_iris_input(input_data)
        if not validation["valid"]:
            total_errors += 1
            return jsonify(format_error_response(
                validation["message"], "validation_error", input_data
            )), 400
        
        # Model prediction
        model = get_model()
        prediction_result = model.predict(input_data)
        
        # Format response
        response = format_prediction_response(
            prediction_result, input_data, request_id
        )
        
        total_predictions += 1
        logger.info(f"Prediction successful: {request_id}")
        
        return jsonify(response), 200
        
    except Exception as e:
        total_errors += 1
        logger.error(f"Prediction error {request_id}: {str(e)}")
        return jsonify(format_error_response(
            str(e), "prediction_error", request.json
        )), 500


@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """Batch prediction endpoint"""
    global total_predictions, total_errors
    request_id = str(uuid.uuid4())
    
    try:
        # Input validation
        if not request.json:
            total_errors += 1
            return jsonify(format_error_response(
                "No JSON data provided", "missing_json"
            )), 400
        
        input_data = request.json
        
        # Validate batch input
        validation = validate_batch_input(input_data)
        if not validation["valid"]:
            total_errors += 1
            return jsonify(format_error_response(
                validation["message"], "batch_validation_error", input_data
            )), 400
        
        # Batch prediction
        model = get_model()
        predictions = model.predict_batch(input_data)
        
        # Format response
        response = format_batch_response(
            predictions, input_data, request_id
        )
        
        total_predictions += len(input_data)
        logger.info(f"Batch prediction successful: {request_id}, size: {len(input_data)}")
        
        return jsonify(response), 200
        
    except Exception as e:
        total_errors += 1
        logger.error(f"Batch prediction error {request_id}: {str(e)}")
        return jsonify(format_error_response(
            str(e), "batch_prediction_error", request.json
        )), 500


@app.route('/model/info', methods=['GET'])
def model_info():
    """Model bilgileri endpoint"""
    try:
        model = get_model()
        info = model.get_model_info()
        
        # Feature importance ekle
        try:
            info["feature_importance"] = model.get_feature_importance()
        except Exception:
            info["feature_importance"] = "Not available"
        
        return jsonify({
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "model_info": info
        }), 200
        
    except Exception as e:
        logger.error(f"Model info error: {str(e)}")
        return jsonify(format_error_response(
            str(e), "model_info_error"
        )), 500


@app.route('/metrics', methods=['GET'])
def metrics():
    """API metrics endpoint"""
    try:
        model = get_model()
        
        # API metrics
        api_metrics = calculate_api_metrics(
            start_time, total_predictions, total_errors
        )
        
        # Model metrics
        model_metrics = {
            "model_predictions": model.get_prediction_count(),
            "model_accuracy": model.accuracy,
            "model_version": model.get_version()
        }
        
        return jsonify({
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "api_metrics": api_metrics,
            "model_metrics": model_metrics
        }), 200
        
    except Exception as e:
        logger.error(f"Metrics error: {str(e)}")
        return jsonify(format_error_response(
            str(e), "metrics_error"
        )), 500


@app.route('/samples', methods=['GET'])
def samples():
    """Sample data endpoint"""
    try:
        sample_data = get_sample_iris_data()
        
        return jsonify({
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "samples": sample_data,
            "usage": "Use these samples to test the /predict endpoint"
        }), 200
        
    except Exception as e:
        logger.error(f"Samples error: {str(e)}")
        return jsonify(format_error_response(
            str(e), "samples_error"
        )), 500


@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return jsonify({
        "status": "error",
        "timestamp": datetime.now().isoformat(),
        "error": {
            "message": "Endpoint not found",
            "code": "not_found"
        },
        "available_endpoints": [
            "/", "/health", "/predict", "/predict/batch",
            "/model/info", "/metrics", "/samples"
        ]
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """405 error handler"""
    return jsonify({
        "status": "error", 
        "timestamp": datetime.now().isoformat(),
        "error": {
            "message": "Method not allowed",
            "code": "method_not_allowed"
        }
    }), 405


@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return jsonify({
        "status": "error",
        "timestamp": datetime.now().isoformat(),
        "error": {
            "message": "Internal server error",
            "code": "internal_error"
        }
    }), 500


if __name__ == '__main__':
    # Development server
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    
    logger.info(f"Starting Iris Classification API on port {port}")
    logger.info(f"Debug mode: {debug}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)