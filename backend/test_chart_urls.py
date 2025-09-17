"""
Quick test to see if Flask service is accessible
"""

import requests

def test_flask_health():
    try:
        response = requests.get("http://localhost:5001/health", timeout=5)
        print(f"Flask service: {'✅ Running' if response.status_code == 200 else '❌ Error'}")
        print(f"Response: {response.text}")
    except Exception as e:
        print(f"Flask service: ❌ Not accessible - {e}")

def test_recent_chart():
    import os
    charts_dir = "charts"
    if os.path.exists(charts_dir):
        charts = [f for f in os.listdir(charts_dir) if f.endswith('.png')]
        if charts:
            latest = charts[-1]
            print(f"Latest chart: {latest}")
            
            # Test Flask direct access
            try:
                response = requests.get(f"http://localhost:5001/get-chart/{latest}", timeout=5)
                print(f"Flask chart access: {'✅ OK' if response.status_code == 200 else '❌ Failed'}")
            except Exception as e:
                print(f"Flask chart access: ❌ {e}")
                
            # Test Node.js proxy
            try:
                response = requests.get(f"http://localhost:4000/api/analyze/lab-chart/{latest}", timeout=5)
                print(f"Node.js chart access: {'✅ OK' if response.status_code == 200 else '❌ Failed'}")
            except Exception as e:
                print(f"Node.js chart access: ❌ {e}")
        else:
            print("No chart files found")
    else:
        print("Charts directory doesn't exist")

if __name__ == "__main__":
    test_flask_health()
    test_recent_chart()