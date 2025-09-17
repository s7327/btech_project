"""
Test the complete flow: upload -> analysis -> visualization display
"""

import requests

def test_complete_flow():
    """Test uploading lab data and getting the visualization HTML"""
    
    lab_query = """
Analyze this lab report:

COMPLETE BLOOD COUNT
Patient: MR. AYAN JAIN

HEMATOLOGY:
* Hb (HEMOGLOBIN): 14.90 g/dl (Reference: 13.0-17.0)
* RBC COUNT: 4.96 million/mcL (Reference: 4.5-5.5) 
* HEMATOCRIT: 46.50 % (Reference: 41.0-50.0)
* MCV: 93.80 fL (Reference: 80.0-100.0)
* MCH: 30.00 pg (Reference: 27.0-33.0)
* MCHC: 32.00 g/dl (Reference: 32.0-36.0)
* RDW: 12.00 % (Reference: 11.5-14.5)

WHITE BLOOD CELLS:
* TLC: 5.42 thousand/mcL (Reference: 4.0-11.0)
* NEUTROPHILS: 61.30 % (Reference: 50.0-70.0)
* LYMPHOCYTES: 24.70 % (Reference: 20.0-40.0)
* EOSINOPHILS: 7.90 % (Reference: 1.0-6.0) [HIGH]
* MONOCYTES: 5.70 % (Reference: 2.0-8.0)
* BASOPHILS: 0.40 % (Reference: 0.0-2.0)

PLATELETS:
* PLATELET COUNT: 289.00 thousand/mcL (Reference: 150.0-450.0)
* MPV: 9.10 fL (Reference: 7.5-11.5)
"""
    
    print("🧪 Testing complete lab analysis flow...")
    
    try:
        data = {'query': lab_query}
        
        response = requests.post(
            "http://localhost:4000/api/analyze/",
            data=data,
            timeout=60
        )
        
        print(f"📡 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            response_html = result.get('response', '')
            
            print("✅ Analysis successful!")
            
            # Look for visualization section
            if 'lab-visualization-section' in response_html:
                print("🎯 Lab visualization section found!")
                
                # Extract and show the visualization HTML
                import re
                viz_match = re.search(r'<div class="lab-visualization-section">(.*?)</div>', response_html, re.DOTALL)
                if viz_match:
                    viz_html = viz_match.group(1)
                    print("\n📊 VISUALIZATION HTML:")
                    print("=" * 50)
                    print(viz_html)
                    print("=" * 50)
                    
                    # Look for image src
                    img_match = re.search(r'src="([^"]+)"', viz_html)
                    if img_match:
                        img_src = img_match.group(1)
                        print(f"\n🖼️ Image source: {img_src}")
                        
                        # Test if the image URL works
                        if img_src.startswith('/'):
                            img_url = f"http://localhost:4000{img_src}"
                        else:
                            img_url = img_src
                            
                        print(f"🔍 Testing image URL: {img_url}")
                        img_response = requests.get(img_url, timeout=10)
                        print(f"📸 Image access: {'✅ Success' if img_response.status_code == 200 else '❌ Failed'} ({img_response.status_code})")
                        
                        if img_response.status_code != 200:
                            print(f"❌ Image error: {img_response.text[:200]}")
                    else:
                        print("❌ No image src found in visualization HTML")
                else:
                    print("❌ Could not extract visualization HTML details")
            else:
                print("❌ No lab visualization section found")
                print("Response preview:", response_html[:500] + "...")
                
        else:
            print(f"❌ Analysis failed: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_complete_flow()