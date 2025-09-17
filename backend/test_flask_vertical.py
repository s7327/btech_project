#!/usr/bin/env python3

import requests
import json

# Test data for the Flask service
test_data = {
    "lab_data": {
        "HEMOGLOBIN": [14.5, [13.0, 17.0]],
        "WBC COUNT": [7.2, [4.0, 11.0]], 
        "PLATELET COUNT": [320, [150.0, 450.0]],
        "RBC COUNT": [4.8, [4.5, 5.5]],
        "GLUCOSE": [95, [70.0, 110.0]]
    },
    "patient_name": "Test Patient"
}

# Send request to Flask service
try:
    response = requests.post(
        "http://localhost:5001/create-from-data",
        json=test_data,
        headers={'Content-Type': 'application/json'},
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Flask service test successful!")
        print(f"📊 Chart filename: {result['chart_filename']}")
        print(f"🔍 Abnormal count: {result['abnormal_count']}")
        print(f"📈 Chart should now be VERTICAL orientation")
        
        # Test chart access
        chart_url = f"http://localhost:5001/get-chart/{result['chart_filename']}"
        chart_response = requests.get(chart_url)
        if chart_response.status_code == 200:
            print(f"✅ Chart accessible at: {chart_url}")
            print(f"📏 Chart size: {len(chart_response.content)} bytes")
        else:
            print(f"❌ Chart not accessible: {chart_response.status_code}")
    else:
        print(f"❌ Flask service error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Error testing Flask service: {e}")