"""
Test the new create-from-data endpoint
"""

import requests
import json

def test_create_from_data():
    # AYAN JAIN's lab data
    lab_data = {
        "HEMOGLOBIN": [14.90, [13.0, 17.0]],
        "RBC COUNT": [4.96, [4.5, 5.5]],
        "HEMATOCRIT": [46.50, [41.0, 50.0]],
        "MCV": [93.80, [80.0, 100.0]],
        "MCH": [30.00, [27.0, 33.0]],
        "MCHC": [32.00, [32.0, 36.0]],
        "RDW": [12.00, [11.5, 14.5]],
        "TLC": [5.42, [4.0, 11.0]],
        "NEUTROPHILS": [61.30, [50.0, 70.0]],
        "LYMPHOCYTES": [24.70, [20.0, 40.0]],
        "EOSINOPHILS": [7.90, [1.0, 6.0]],  # Abnormal
        "MONOCYTES": [5.70, [2.0, 8.0]],
        "BASOPHILS": [0.40, [0.0, 2.0]],
        "PLATELET COUNT": [289.00, [150.0, 450.0]],
        "MPV": [9.10, [7.5, 11.5]],
    }
    
    payload = {
        "lab_data": lab_data,
        "patient_name": "MR. AYAN JAIN"
    }
    
    print("🧪 Testing create-from-data endpoint...")
    print(f"📊 Sending {len(lab_data)} lab tests")
    
    try:
        response = requests.post(
            "http://localhost:5001/create-from-data",
            json=payload,
            timeout=30
        )
        
        print(f"📡 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success!")
            print(f"   Extracted tests: {result.get('extracted_tests', 'N/A')}")
            print(f"   Abnormal tests: {result.get('abnormal_count', 'N/A')}")
            print(f"   Chart filename: {result.get('chart_filename', 'N/A')}")
            
            if result.get('abnormal_results'):
                print("⚠️ Abnormal results:")
                for abnormal in result['abnormal_results']:
                    print(f"   • {abnormal['test']}: {abnormal['value']} ({abnormal['status']})")
            
            # Test if we can get the chart
            if result.get('chart_filename'):
                chart_url = f"http://localhost:5001/get-chart/{result['chart_filename']}"
                chart_response = requests.get(chart_url)
                print(f"📊 Chart access: {'✅ Success' if chart_response.status_code == 200 else '❌ Failed'}")
                
        else:
            print(f"❌ Failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_create_from_data()