"""
Test the visualization service directly to see what response it returns
"""

import requests
import json

def test_visualization_service():
    """Test the Python Flask service directly"""
    
    # Test data extracted from AYAN JAIN's report
    lab_data = {
        "HEMOGLOBIN": [14.90, [13.0, 17.0]],
        "RBC COUNT": [4.96, [4.5, 5.5]],
        "HEMATOCRIT": [46.50, [41.0, 50.0]],
        "EOSINOPHILS": [7.90, [1.0, 6.0]],  # Abnormal
        "PLATELET COUNT": [289.00, [150.0, 450.0]]
    }
    
    payload = {
        "lab_data": lab_data,
        "patient_name": "MR. AYAN JAIN"
    }
    
    print("🧪 Testing Flask visualization service directly...")
    print(f"📊 Sending {len(lab_data)} lab tests")
    
    try:
        response = requests.post(
            "http://localhost:5001/create-from-data",
            json=payload,
            timeout=30
        )
        
        print(f"📡 Response status: {response.status_code}")
        print(f"📄 Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Service responded successfully!")
            print("📋 Full response:")
            print(json.dumps(result, indent=2))
            
            # Check key fields
            chart_filename = result.get('chart_filename')
            success = result.get('success')
            abnormal_count = result.get('abnormal_count')
            
            print(f"\n🔍 Key fields:")
            print(f"   success: {success}")
            print(f"   chart_filename: {chart_filename}")
            print(f"   abnormal_count: {abnormal_count}")
            
            if chart_filename:
                # Test if chart can be accessed
                chart_url = f"http://localhost:5001/get-chart/{chart_filename}"
                print(f"\n🖼️ Testing chart access: {chart_url}")
                
                chart_response = requests.get(chart_url)
                print(f"   Chart access: {'✅ Success' if chart_response.status_code == 200 else '❌ Failed'} ({chart_response.status_code})")
                
                if chart_response.status_code == 200:
                    print(f"   Chart size: {len(chart_response.content)} bytes")
                    print(f"   Content-Type: {chart_response.headers.get('Content-Type')}")
            else:
                print("❌ No chart_filename in response!")
                
        else:
            print(f"❌ Service failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_visualization_service()