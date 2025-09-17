"""
Test what createVisualizationFromLabData actually returns
"""

import requests
import json

def test_visualization_response():
    """Test the exact response format from createVisualizationFromLabData"""
    
    # Test data that should work
    lab_data = {
        "HEMOGLOBIN": [14.90, [13.0, 17.0]],
        "EOSINOPHILS": [7.90, [1.0, 6.0]]  # Abnormal
    }
    
    print("🧪 Testing createVisualizationFromLabData response format...")
    
    try:
        payload = {
            "lab_data": lab_data,
            "patient_name": "TEST PATIENT"
        }
        
        response = requests.post(
            "http://localhost:5001/create-from-data",
            json=payload,
            timeout=30
        )
        
        print(f"📡 Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Response received!")
            print("\n📋 FULL RESPONSE:")
            print(json.dumps(result, indent=2))
            
            # Check specific fields that the Node.js code expects
            print(f"\n🔍 KEY FIELDS:")
            print(f"   success: {result.get('success')}")
            print(f"   chart_filename: {result.get('chart_filename')}")
            print(f"   abnormal_count: {result.get('abnormal_count')}")
            print(f"   abnormal_results: {result.get('abnormal_results')}")
            
            # Check if response has all required fields for Node.js
            required_fields = ['success', 'chart_filename', 'abnormal_count']
            missing_fields = [field for field in required_fields if field not in result]
            
            if missing_fields:
                print(f"\n❌ MISSING FIELDS: {missing_fields}")
                print("   ^ This is why the chart isn't showing!")
            else:
                print(f"\n✅ All required fields present")
                
                # Test if chart file actually exists
                chart_filename = result.get('chart_filename')
                if chart_filename:
                    chart_url = f"http://localhost:5001/get-chart/{chart_filename}"
                    try:
                        chart_test = requests.get(chart_url, timeout=5)
                        print(f"   Chart file accessible: {'✅' if chart_test.status_code == 200 else '❌'}")
                    except:
                        print(f"   Chart file accessible: ❌")
                        
        else:
            print(f"❌ Failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_visualization_response()