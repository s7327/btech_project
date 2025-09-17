"""
Debug the exact chart image issue
"""

import requests
import os
import re

def debug_chart_issue():
    """Debug exactly what's happening with the chart"""
    
    print("🔍 DEBUGGING CHART ISSUE")
    print("=" * 50)
    
    # 1. Check if charts directory exists and has files
    charts_dir = "charts"
    if os.path.exists(charts_dir):
        chart_files = [f for f in os.listdir(charts_dir) if f.endswith('.png')]
        print(f"📁 Charts directory: {len(chart_files)} files")
        for f in chart_files[-3:]:  # Show last 3
            print(f"   - {f}")
    else:
        print("❌ Charts directory missing!")
        return
    
    if not chart_files:
        print("❌ No chart files found!")
        return
    
    latest_chart = chart_files[-1]
    print(f"\n🎯 Testing latest chart: {latest_chart}")
    
    # 2. Test Flask service directly
    print("\n🔗 Testing Flask service...")
    try:
        flask_health = requests.get("http://localhost:5001/health", timeout=5)
        print(f"   Flask health: {'✅' if flask_health.status_code == 200 else '❌'} ({flask_health.status_code})")
    except Exception as e:
        print(f"   Flask health: ❌ {e}")
        print("   🚨 FLASK SERVICE NOT RUNNING!")
        return
    
    # 3. Test direct chart access via Flask
    print(f"\n📊 Testing chart via Flask...")
    flask_chart_url = f"http://localhost:5001/get-chart/{latest_chart}"
    try:
        flask_response = requests.get(flask_chart_url, timeout=10)
        print(f"   Flask chart: {'✅' if flask_response.status_code == 200 else '❌'} ({flask_response.status_code})")
        if flask_response.status_code == 200:
            print(f"   Chart size: {len(flask_response.content)} bytes")
            print(f"   Content-Type: {flask_response.headers.get('Content-Type')}")
    except Exception as e:
        print(f"   Flask chart: ❌ {e}")
    
    # 4. Test Node.js proxy
    print(f"\n🔗 Testing chart via Node.js...")
    node_chart_url = f"http://localhost:4000/api/analyze/lab-chart/{latest_chart}"
    try:
        node_response = requests.get(node_chart_url, timeout=10)
        print(f"   Node.js chart: {'✅' if node_response.status_code == 200 else '❌'} ({node_response.status_code})")
        if node_response.status_code == 200:
            print(f"   Chart size: {len(node_response.content)} bytes")
            print(f"   Content-Type: {node_response.headers.get('Content-Type')}")
        else:
            print(f"   Error: {node_response.text[:200]}")
    except Exception as e:
        print(f"   Node.js chart: ❌ {e}")
    
    # 5. Test lab analysis and extract actual image URL
    print(f"\n🧪 Testing lab analysis to get actual image URL...")
    lab_query = """
Lab Report: AYAN JAIN
* HEMOGLOBIN: 14.90 g/dl
* EOSINOPHILS: 7.90 %
* PLATELET COUNT: 289.00
"""
    
    try:
        analysis_response = requests.post(
            "http://localhost:4000/api/analyze/",
            data={'query': lab_query},
            timeout=30
        )
        
        if analysis_response.status_code == 200:
            result = analysis_response.json()
            html = result.get('response', '')
            
            # Extract actual image URL from HTML
            img_matches = re.findall(r'<img[^>]+src="([^"]+)"', html)
            if img_matches:
                actual_img_url = img_matches[0]
                print(f"   🖼️ Found image URL: {actual_img_url}")
                
                # Test the actual URL
                if actual_img_url.startswith('/'):
                    full_url = f"http://localhost:4000{actual_img_url}"
                else:
                    full_url = actual_img_url
                
                print(f"   🔗 Testing actual URL: {full_url}")
                
                try:
                    img_response = requests.get(full_url, timeout=10)
                    print(f"   Actual image: {'✅' if img_response.status_code == 200 else '❌'} ({img_response.status_code})")
                    if img_response.status_code != 200:
                        print(f"   Error: {img_response.text[:200]}")
                except Exception as e:
                    print(f"   Actual image: ❌ {e}")
            else:
                print("   ❌ No image URL found in HTML!")
                print("   HTML preview:", html[:500])
        else:
            print(f"   Analysis failed: {analysis_response.status_code}")
            
    except Exception as e:
        print(f"   Analysis error: ❌ {e}")
    
    print("\n" + "=" * 50)
    print("🎯 NEXT STEPS:")
    print("1. Check which step fails ❌")
    print("2. If Flask fails: restart Flask service")
    print("3. If Node.js proxy fails: check CORS/routing")
    print("4. If analysis fails: check lab detection")

if __name__ == "__main__":
    debug_chart_issue()