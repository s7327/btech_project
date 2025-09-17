"""
Test if the chart images can be accessed through the API
"""

import requests
import os

def test_chart_access():
    """Test accessing chart images through Node.js backend"""
    
    # Check what charts are available
    charts_dir = "charts"
    if os.path.exists(charts_dir):
        chart_files = [f for f in os.listdir(charts_dir) if f.endswith('.png')]
        print(f"📊 Available charts: {len(chart_files)}")
        
        if chart_files:
            # Test the latest chart
            latest_chart = sorted(chart_files)[-1]
            print(f"🎯 Testing chart: {latest_chart}")
            
            # Test direct Flask access
            flask_url = f"http://localhost:5001/get-chart/{latest_chart}"
            print(f"🔍 Testing Flask URL: {flask_url}")
            
            try:
                flask_response = requests.get(flask_url, timeout=10)
                print(f"   Flask access: {'✅ Success' if flask_response.status_code == 200 else '❌ Failed'} ({flask_response.status_code})")
                if flask_response.status_code == 200:
                    print(f"   Content-Type: {flask_response.headers.get('Content-Type', 'N/A')}")
                    print(f"   Content-Length: {len(flask_response.content)} bytes")
            except Exception as e:
                print(f"   Flask error: {e}")
            
            # Test Node.js proxy
            node_url = f"http://localhost:4000/api/analyze/lab-chart/{latest_chart}"
            print(f"🔍 Testing Node.js URL: {node_url}")
            
            try:
                node_response = requests.get(node_url, timeout=10)
                print(f"   Node.js access: {'✅ Success' if node_response.status_code == 200 else '❌ Failed'} ({node_response.status_code})")
                if node_response.status_code == 200:
                    print(f"   Content-Type: {node_response.headers.get('Content-Type', 'N/A')}")
                    print(f"   Content-Length: {len(node_response.content)} bytes")
                else:
                    print(f"   Error response: {node_response.text[:200]}")
            except Exception as e:
                print(f"   Node.js error: {e}")
                
        else:
            print("❌ No chart files found")
    else:
        print("❌ Charts directory not found")

if __name__ == "__main__":
    test_chart_access()