"""
Test the full integration: Gemini analysis text -> Lab visualization
"""

import requests
import json

def test_full_integration():
    # Simulate the Gemini analysis text that our backend receives
    gemini_analysis_text = """
Based on the lab report analysis:

Lab Test Results for MR. AYAN JAIN:

* Hb (HEMOGLOBIN): 14.90 g/dl (Normal range: 13.0-17.0 g/dl)
* RBC COUNT: 4.96 million/mcL (Normal range: 4.5-5.5 million/mcL)  
* HEMATOCRIT: 46.50 % (Normal range: 41.0-50.0 %)
* MCV: 93.80 fL (Normal range: 80.0-100.0 fL)
* MCH: 30.00 pg (Normal range: 27.0-33.0 pg)
* MCHC: 32.00 g/dl (Normal range: 32.0-36.0 g/dl)
* RDW: 12.00 % (Normal range: 11.5-14.5 %)
* TLC: 5.42 thousand/mcL (Normal range: 4.0-11.0 thousand/mcL)
* NEUTROPHILS: 61.30 % (Normal range: 50.0-70.0 %)
* LYMPHOCYTES: 24.70 % (Normal range: 20.0-40.0 %)
* EOSINOPHILS: 7.90 % (Normal range: 1.0-6.0 %) ⚠️ ABNORMAL - HIGH
* MONOCYTES: 5.70 % (Normal range: 2.0-8.0 %)
* BASOPHILS: 0.40 % (Normal range: 0.0-2.0 %)
* PLATELET COUNT: 289.00 thousand/mcL (Normal range: 150.0-450.0 thousand/mcL)
* MPV: 9.10 fL (Normal range: 7.5-11.5 fL)

Overall Assessment:
- Most parameters are within normal limits
- Slightly elevated Eosinophils (7.90%) indicates possible allergic reaction or parasitic infection
"""

    # Test the Node.js backend endpoint that would call our Python service
    print("🧪 Testing full integration with Node.js backend...")
    
    # Payload that simulates what the frontend sends
    payload = {
        "analysis": gemini_analysis_text,
        "patient_name": "MR. AYAN JAIN"
    }
    
    try:
        # This would be the endpoint that processes the analysis and creates visualization
        response = requests.post(
            "http://localhost:4000/api/create-visualization",
            json=payload,
            timeout=30
        )
        
        print(f"📡 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Full integration successful!")
            print(f"   Chart URL: {result.get('chart_url', 'N/A')}")
            print(f"   Tests analyzed: {result.get('tests_count', 'N/A')}")
            print(f"   Abnormal results: {result.get('abnormal_count', 'N/A')}")
        else:
            print(f"❌ Failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_full_integration()