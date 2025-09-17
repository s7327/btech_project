"""
Demo script for Lab Report Visualization
Shows how to integrate the lab report visualizer with your existing pipeline.

Usage:
    python demo_lab_analysis.py [pdf_path] [output_path]
"""

import sys
import os
from lab_report_visualizer import LabReportVisualizer


def demo_with_sample_data():
    """
    Demo with hardcoded sample data (useful for testing without PDF)
    """
    print("Running demo with sample data...")
    
    # Create sample lab data
    sample_results = {
        "Hemoglobin (Hb)": (14.9, (13.0, 17.0)),
        "White Blood Cells": (8.5, (4.0, 11.0)),
        "Platelets": (320, (150, 450)),
        "Glucose": (110, (70, 100)),  # Slightly high
        "Cholesterol": (250, (150, 200)),  # High
        "Creatinine": (1.1, (0.7, 1.3)),
        "ALT": (45, (10, 40)),  # Slightly high
        "Eosinophils": (7.9, (1.0, 6.0)),  # High
    }
    
    # Initialize visualizer
    visualizer = LabReportVisualizer()
    
    # Create visualization
    output_path = "uploads/demo_lab_chart.png"
    success = visualizer.create_visualization(
        sample_results, 
        output_path, 
        "Demo Patient"
    )
    
    if success:
        print(f"Demo chart created: {output_path}")
        
        # Analyze results
        abnormal_count = 0
        for test_name, (value, ref_range) in sample_results.items():
            color = visualizer.get_color(value, ref_range)
            if color != "green":
                abnormal_count += 1
                status = "slightly abnormal" if color == "orange" else "abnormal"
                print(f"⚠️  {test_name}: {value} ({status})")
        
        print(f"\nSummary: {abnormal_count}/{len(sample_results)} tests are outside normal range")
    else:
        print("Failed to create demo chart")


def demo_with_pdf(pdf_path, output_path=None):
    """
    Demo with actual PDF file
    """
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file not found: {pdf_path}")
        return
    
    if output_path is None:
        output_path = "uploads/lab_analysis_result.png"
    
    print(f"Analyzing PDF: {pdf_path}")
    
    # Initialize visualizer
    visualizer = LabReportVisualizer()
    
    # Run complete analysis
    results = visualizer.analyze_report(pdf_path, output_path, "Patient")
    
    # Print results
    print("\n" + "="*60)
    print("LAB REPORT ANALYSIS RESULTS")
    print("="*60)
    
    if results["success"]:
        print(f"✅ Analysis completed successfully!")
        print(f"📊 Tests extracted: {results['extracted_tests']}")
        print(f"⚠️  Abnormal tests: {results['abnormal_tests']}")
        print(f"📁 Chart saved: {results['visualization_path']}")
        
        if results.get('abnormal_results'):
            print("\n🔍 ABNORMAL RESULTS:")
            for result in results['abnormal_results']:
                print(f"   • {result['test']}: {result['value']} "
                      f"(Normal: {result['reference_range'][0]}-{result['reference_range'][1]}) "
                      f"- {result['status'].upper()}")
        else:
            print("\n✅ All test results are within normal range!")
            
    else:
        print(f"❌ Analysis failed: {results['message']}")


def integrate_with_existing_pipeline_example():
    """
    Example showing how to integrate with your existing Gemini pipeline
    """
    print("\n" + "="*60)
    print("INTEGRATION EXAMPLE")
    print("="*60)
    
    example_code = '''
# Example integration with your existing pipeline:

from lab_report_visualizer import LabReportVisualizer
import your_gemini_module  # Your existing Gemini integration

def process_lab_report(pdf_path, patient_id):
    """
    Complete lab report processing pipeline
    """
    
    # 1. Existing Gemini summarization
    gemini_summary = your_gemini_module.summarize_report(pdf_path)
    
    # 2. NEW: Visual analysis
    visualizer = LabReportVisualizer()
    viz_results = visualizer.analyze_report(
        pdf_path, 
        f"uploads/patient_{patient_id}_chart.png",
        f"Patient {patient_id}"
    )
    
    # 3. Combine results
    combined_results = {
        "patient_id": patient_id,
        "gemini_summary": gemini_summary,
        "visualization": {
            "success": viz_results["success"],
            "chart_path": viz_results["visualization_path"],
            "abnormal_count": viz_results["abnormal_tests"],
            "total_tests": viz_results["extracted_tests"]
        },
        "detailed_results": viz_results.get("results", {}),
        "abnormal_findings": viz_results.get("abnormal_results", [])
    }
    
    return combined_results

# Usage in your API endpoint:
@app.route('/analyze-report', methods=['POST'])
def analyze_report():
    pdf_file = request.files['pdf']
    patient_id = request.form.get('patient_id')
    
    # Save uploaded PDF
    pdf_path = f"uploads/{patient_id}_report.pdf"
    pdf_file.save(pdf_path)
    
    # Process with combined pipeline
    results = process_lab_report(pdf_path, patient_id)
    
    return jsonify(results)
    '''
    
    print(example_code)


def main():
    """
    Main demo function
    """
    print("🧪 Lab Report Visualization Demo")
    print("="*40)
    
    if len(sys.argv) >= 2:
        # PDF path provided
        pdf_path = sys.argv[1]
        output_path = sys.argv[2] if len(sys.argv) >= 3 else None
        demo_with_pdf(pdf_path, output_path)
    else:
        # Run sample data demo
        demo_with_sample_data()
    
    # Show integration example
    integrate_with_existing_pipeline_example()
    
    print("\n🎉 Demo completed!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r lab_requirements.txt")
    print("2. Test with your PDF: python demo_lab_analysis.py your_report.pdf")
    print("3. Integrate with your existing pipeline using the example above")


if __name__ == "__main__":
    main()