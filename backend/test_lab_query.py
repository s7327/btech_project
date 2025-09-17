"""
Create a test lab report that mimics the AYAN JAIN format for testing
"""

import requests
from io import BytesIO

def test_with_lab_data():
    """Test by sending a query that contains lab data"""
    
    # Simulate lab report analysis that would trigger visualization
    lab_query = """
Analyze this lab report:

Complete Blood Count Report
Patient: MR. AYAN JAIN
Date: 2024-09-17

HEMATOLOGY:
- Hb (HEMOGLOBIN): 14.90 g/dl (Reference: 13.0-17.0)
- RBC COUNT: 4.96 million/mcL (Reference: 4.5-5.5)
- HEMATOCRIT: 46.50 % (Reference: 41.0-50.0)
- MCV: 93.80 fL (Reference: 80.0-100.0)
- MCH: 30.00 pg (Reference: 27.0-33.0)
- MCHC: 32.00 g/dl (Reference: 32.0-36.0)
- RDW: 12.00 % (Reference: 11.5-14.5)

WHITE BLOOD CELLS:
- TLC: 5.42 thousand/mcL (Reference: 4.0-11.0)
- NEUTROPHILS: 61.30 % (Reference: 50.0-70.0)
- LYMPHOCYTES: 24.70 % (Reference: 20.0-40.0)
- EOSINOPHILS: 7.90 % (Reference: 1.0-6.0) [HIGH]
- MONOCYTES: 5.70 % (Reference: 2.0-8.0)
- BASOPHILS: 0.40 % (Reference: 0.0-2.0)

PLATELETS:
- PLATELET COUNT: 289.00 thousand/mcL (Reference: 150.0-450.0)
- MPV: 9.10 fL (Reference: 7.5-11.5)

Create detailed analysis and visualization.
"""
    
    print("🧪 Testing with lab data query...")
    
    try:
        # Test text-only query with lab data
        data = {'query': lab_query}
        
        response = requests.post(
            "http://localhost:4000/api/analyze/",
            data=data,
            timeout=60
        )
        
        print(f"📡 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Query successful!")
            
            response_html = result.get('response', '')
            
            # Look for lab visualization
            if 'lab-visualization-section' in response_html:
                print("🎯 Lab visualization detected!")
                
                # Look for chart filename
                import re
                chart_match = re.search(r'data-chart="([^"]+)"', response_html)
                if chart_match:
                    chart_filename = chart_match.group(1)
                    print(f"📊 Chart filename: {chart_filename}")
                    
                    # Test chart access
                    chart_url = f"http://localhost:4000/api/analyze/lab-chart/{chart_filename}"
                    chart_response = requests.get(chart_url)
                    print(f"📈 Chart accessible: {'✅' if chart_response.status_code == 200 else '❌'}")
                    
                    if chart_response.status_code == 200:
                        print(f"📊 Chart size: {len(chart_response.content)} bytes")
                else:
                    print("❌ No chart filename found")
            else:
                print("❌ No lab visualization detected")
                
                # Check if it contains lab keywords
                if any(keyword in response_html.lower() for keyword in ['hemoglobin', 'hb', 'wbc', 'platelet', 'eosinophil']):
                    print("🔍 Response contains lab keywords but no visualization")
                else:
                    print("🔍 Response doesn't contain lab keywords")
                
                print("Response preview:", response_html[:300] + "...")
                
        else:
            print(f"❌ Query failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_with_lab_data()