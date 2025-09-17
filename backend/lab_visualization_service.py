"""
Python Lab Visualization Service
A Flask microservice that handles PDF lab report visualization
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to prevent threading issues

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
import uuid
from lab_report_visualizer import LabReportVisualizer
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize visualizer
visualizer = LabReportVisualizer()

# Create uploads directory if it doesn't exist
UPLOAD_DIR = "uploads"
CHARTS_DIR = "charts"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(CHARTS_DIR, exist_ok=True)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "lab-visualization"})

@app.route('/create-from-data', methods=['POST'])
def create_from_data():
    """
    Create visualization from pre-extracted lab data
    """
    try:
        logger.info("Received request to create visualization from data")
        
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        lab_data = data.get('lab_data', {})
        patient_name = data.get('patient_name', 'Patient')
        
        if not lab_data:
            return jsonify({"error": "No lab data provided"}), 400
        
        logger.info(f"Creating visualization for {len(lab_data)} tests")
        
        # Generate unique filename
        import uuid
        file_id = str(uuid.uuid4())
        chart_filename = f"{file_id}_chart.png"
        chart_path = os.path.join(CHARTS_DIR, chart_filename)
        
        # Convert data format from [value, [low, high]] to (value, (low, high))
        formatted_results = {}
        for test_name, test_data in lab_data.items():
            if len(test_data) == 2:
                value = test_data[0]
                ref_range = tuple(test_data[1])
                formatted_results[test_name] = (value, ref_range)
        
        # Create visualization
        success = visualizer.create_visualization(
            formatted_results, 
            chart_path, 
            patient_name
        )
        
        if success:
            # Analyze abnormal results
            abnormal_results = []
            for test_name, (value, ref_range) in formatted_results.items():
                color = visualizer.get_color(value, ref_range)
                if color != "green":
                    abnormal_results.append({
                        "test": test_name,
                        "value": value,
                        "reference_range": ref_range,
                        "status": "slightly abnormal" if color == "orange" else "abnormal"
                    })
            
            response_data = {
                "success": True,
                "message": "Visualization created successfully",
                "extracted_tests": len(formatted_results),
                "abnormal_count": len(abnormal_results),
                "chart_filename": chart_filename,
                "abnormal_results": abnormal_results,
                "lab_data": formatted_results
            }
            
            logger.info(f"Visualization created: {len(formatted_results)} tests, {len(abnormal_results)} abnormal")
            return jsonify(response_data)
        else:
            return jsonify({"error": "Failed to create visualization"}), 500
            
    except Exception as e:
        logger.error(f"Error in create_from_data: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Failed to create visualization: {str(e)}"}), 500

@app.route('/analyze-lab-report', methods=['POST'])
def analyze_lab_report():
    """
    Analyze uploaded PDF lab report and generate visualization
    """
    try:
        logger.info("Received lab report analysis request")
        
        # Check if file is in request
        if 'file' not in request.files:
            logger.error("No file in request")
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['file']
        if file.filename == '':
            logger.error("Empty filename")
            return jsonify({"error": "No file selected"}), 400
        
        # Get optional patient name
        patient_name = request.form.get('patient_name', 'Patient')
        logger.info(f"Processing for patient: {patient_name}")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        pdf_filename = f"{file_id}.pdf"
        chart_filename = f"{file_id}_chart.png"
        
        pdf_path = os.path.join(UPLOAD_DIR, pdf_filename)
        chart_path = os.path.join(CHARTS_DIR, chart_filename)
        
        # Save uploaded file
        file.save(pdf_path)
        logger.info(f"Saved PDF: {pdf_path}")
        
        # Verify file was saved
        if not os.path.exists(pdf_path):
            logger.error(f"Failed to save PDF file: {pdf_path}")
            return jsonify({"error": "Failed to save uploaded file"}), 500
        
        # Check file size
        file_size = os.path.getsize(pdf_path)
        logger.info(f"PDF file size: {file_size} bytes")
        
        if file_size == 0:
            logger.error("Uploaded file is empty")
            return jsonify({"error": "Uploaded file is empty"}), 400
        
        # Analyze the report
        logger.info("Starting analysis...")
        results = visualizer.analyze_report(pdf_path, chart_path, patient_name)
        logger.info(f"Analysis completed. Success: {results['success']}")
        
        # Clean up PDF file
        try:
            os.remove(pdf_path)
            logger.info("Cleaned up PDF file")
        except Exception as e:
            logger.warning(f"Failed to cleanup PDF: {e}")
        
        # Prepare response
        response_data = {
            "success": results.get("success", False),
            "message": results.get("message", "Unknown error"),
            "extracted_tests": results.get("extracted_tests", 0),
            "abnormal_tests": results.get("abnormal_tests", 0),
            "chart_filename": chart_filename if results.get("success", False) else None,
            "abnormal_results": results.get("abnormal_results", []),
            "lab_data": results.get("results", {})
        }
        
        if results["success"]:
            logger.info(f"Analysis successful: {results['extracted_tests']} tests found")
        else:
            logger.warning(f"Analysis failed: {results['message']}")
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error in analyze_lab_report: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500

@app.route('/get-chart/<filename>', methods=['GET'])
def get_chart(filename):
    """
    Serve generated chart images
    """
    try:
        chart_path = os.path.join(CHARTS_DIR, filename)
        
        if not os.path.exists(chart_path):
            return jsonify({"error": "Chart not found"}), 404
        
        return send_file(chart_path, mimetype='image/png')
        
    except Exception as e:
        logger.error(f"Error serving chart: {str(e)}")
        return jsonify({"error": "Failed to serve chart"}), 500

@app.route('/cleanup-chart/<filename>', methods=['DELETE'])
def cleanup_chart(filename):
    """
    Clean up chart file after use
    """
    try:
        chart_path = os.path.join(CHARTS_DIR, filename)
        
        if os.path.exists(chart_path):
            os.remove(chart_path)
            return jsonify({"message": "Chart cleaned up successfully"})
        else:
            return jsonify({"message": "Chart not found"}), 404
            
    except Exception as e:
        logger.error(f"Error cleaning up chart: {str(e)}")
        return jsonify({"error": "Failed to cleanup chart"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)