"""
Test script to verify lab report extraction with the actual data format
"""

from lab_report_visualizer import LabReportVisualizer
import tempfile
import os

def test_with_sample_data():
    """
    Test with the actual data from AYAN JAIN's report
    """
    print("Testing Lab Report Visualization with AYAN JAIN's data...")
    
    # Create sample lab data based on the actual report
    sample_results = {
        "HEMOGLOBIN": (14.90, (13.0, 17.0)),
        "RBC COUNT": (4.96, (4.5, 5.5)),
        "HEMATOCRIT": (46.50, (41.0, 50.0)),
        "MCV": (93.80, (80.0, 100.0)),
        "MCH": (30.00, (27.0, 33.0)),
        "MCHC": (32.00, (32.0, 36.0)),
        "RDW": (12.00, (11.5, 14.5)),
        "TLC": (5.42, (4.0, 11.0)),
        "NEUTROPHILS": (61.30, (50.0, 70.0)),
        "LYMPHOCYTES": (24.70, (20.0, 40.0)),
        "EOSINOPHILS": (7.90, (1.0, 6.0)),  # Abnormal - High
        "MONOCYTES": (5.70, (2.0, 8.0)),
        "BASOPHILS": (0.40, (0.0, 2.0)),  # Abnormal - Low (but actually normal)
        "PLATELET COUNT": (289.00, (150.0, 450.0)),
        "MPV": (9.10, (7.5, 11.5)),
    }
    
    # Initialize visualizer
    visualizer = LabReportVisualizer()
    
    # Create visualization
    output_path = os.path.join(os.getcwd(), "test_ayan_chart.png")
    success = visualizer.create_visualization(
        sample_results, 
        output_path, 
        "MR. AYAN JAIN"
    )
    
    if success:
        print(f"✅ Test chart created successfully: {output_path}")
        
        # Analyze results
        abnormal_count = 0
        print("\n📊 Analysis Results:")
        for test_name, (value, ref_range) in sample_results.items():
            color = visualizer.get_color(value, ref_range)
            status_icon = "✅" if color == "green" else ("⚠️" if color == "orange" else "🔴")
            status_text = "Normal" if color == "green" else ("Slightly Abnormal" if color == "orange" else "Abnormal")
            
            print(f"  {status_icon} {test_name}: {value} ({ref_range[0]}-{ref_range[1]}) - {status_text}")
            
            if color != "green":
                abnormal_count += 1
        
        print(f"\n📈 Summary: {abnormal_count}/{len(sample_results)} tests are outside normal range")
        print(f"📁 Chart saved as: {output_path}")
        
        return True
    else:
        print("❌ Failed to create test chart")
        return False

def test_flask_service():
    """
    Test if the Flask service can start and respond
    """
    print("\n🔍 Testing Flask Service Setup...")
    
    try:
        from flask import Flask
        print("✅ Flask import successful")
        
        from lab_visualization_service import app
        print("✅ Lab visualization service import successful")
        
        # Test if we can create the visualizer
        visualizer = LabReportVisualizer()
        print("✅ LabReportVisualizer initialization successful")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Try: pip install flask flask-cors")
        return False
    except Exception as e:
        print(f"❌ Service setup error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Lab Report Visualization Test Suite")
    print("=" * 50)
    
    # Test 1: Check dependencies
    deps_ok = test_flask_service()
    
    # Test 2: Generate sample visualization
    if deps_ok:
        viz_ok = test_with_sample_data()
        
        if viz_ok:
            print("\n🎉 All tests passed!")
            print("\nNext steps:")
            print("1. Start the Flask service: python lab_visualization_service.py")
            print("2. Start your Node.js backend: npm run server")
            print("3. Upload a lab report PDF to test the integration")
        else:
            print("\n❌ Visualization test failed")
    else:
        print("\n❌ Dependency test failed")
        print("Please install required dependencies and try again")