"""
Test lab analysis with the updated reference ranges
"""

import requests

def test_updated_ranges():
    """Test with the same AYAN JAIN data to see if ranges are fixed"""
    
    lab_query = """
COMPLETE BLOOD COUNT - MR. AYAN JAIN

HEMATOLOGY:
* Hb (HEMOGLOBIN): 14.90 g/dl
* RBC Count: 4.96 Mill/cumm  
* HCT/ PCV (HEMATOCRIT): 46.50 %
* MCV: 93.80 fL
* MCH: 30.00 pg
* MCHC: 32.00 g/dL
* RDW: 12.00 %
* TLC: 5.42 X10^3/μL
* NEUTROPHILS: 61.30 %
* LYMPHOCYTES: 24.70 %
* EOSINOPHILS: 7.90 %
* MONOCYTES: 5.70 %
* BASOPHILS: 0.40 %
* ABSOLUTE NEUTROPHIL COUNT: 3.32 X10^3/μL
* ABSOLUTE LYMPHOCYTES COUNT: 1.34 X10^3/μL
* ABSOLUTE EOSINIPHIL COUNT: 0.43 X10^3/μL
* ABSOLUTE MONOCYTES COUNT: 0.31 X10^3/μL
* ABSOLUTE BASOPHILS COUNT: 0.02 X10^3/μL
* PLATELET COUNT: 289.00 X10^3/μL
* MPV: 9.10 fL
* PH URINE: 6.00
"""
    
    print("🧪 Testing updated lab analysis...")
    
    try:
        data = {'query': lab_query}
        
        response = requests.post(
            "http://localhost:4000/api/analyze/",
            data=data,
            timeout=60
        )
        
        print(f"📡 Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            html = result.get('response', '')
            
            print("✅ Analysis completed!")
            
            # Look for visualization section
            if 'lab-visualization-section' in html:
                print("🎯 Lab visualization section found!")
                
                # Look for image tag
                if '<img src=' in html:
                    print("📊 Chart image tag found!")
                    
                    # Extract image src
                    import re
                    img_match = re.search(r'src="([^"]+)"', html)
                    if img_match:
                        img_src = img_match.group(1)
                        print(f"🖼️ Chart URL: {img_src}")
                    
                else:
                    print("❌ No chart image tag found")
                    
                # Check for abnormal results
                if 'Abnormal Test Results' in html:
                    abnormal_section = html.split('Abnormal Test Results')[1].split('</ul>')[0]
                    print("\n🔍 Abnormal results preview:")
                    print(abnormal_section[:300] + "...")
                    
            else:
                print("❌ No lab visualization section")
                print("Response preview:", html[:400] + "...")
                
        else:
            print(f"❌ Failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_updated_ranges()