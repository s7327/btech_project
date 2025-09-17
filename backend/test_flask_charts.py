"""
Test Flask chart serving directly
"""

import requests
import os

# Test Flask service directly
def test_flask_charts():
    print("🔍 Testing Flask chart service...")
    
    # List available charts
    charts_dir = "charts"
    if os.path.exists(charts_dir):
        chart_files = [f for f in os.listdir(charts_dir) if f.endswith('.png')]
        print(f"📊 Charts available: {chart_files}")
        
        if chart_files:
            latest_chart = chart_files[-1]  # Get latest chart
            
            # Test Flask endpoint directly
            flask_url = f"http://localhost:5001/get-chart/{latest_chart}"
            print(f"Testing: {flask_url}")
            
            try:
                response = requests.get(flask_url, timeout=5)
                print(f"Flask response: {response.status_code}")
                if response.status_code == 200:
                    print(f"✅ Chart accessible: {len(response.content)} bytes")
                    print(f"Content-Type: {response.headers.get('Content-Type')}")
                else:
                    print(f"❌ Error: {response.text}")
            except Exception as e:
                print(f"❌ Flask error: {e}")
        
        else:
            print("❌ No chart files found")
    else:
        print("❌ Charts directory not found")

if __name__ == "__main__":
    test_flask_charts()