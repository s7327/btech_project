"""
Simple test to check if lab detection is working
"""

import requests
import time

def simple_lab_test():
    """Simple test with lab keywords"""
    
    # Simple lab query with clear keywords
    data = {
        'query': 'Lab results: Hemoglobin 14.9 g/dl, RBC 4.96, Platelets 289, WBC 5.42'
    }
    
    print("🧪 Testing simple lab query...")
    print("Query:", data['query'])
    
    try:
        response = requests.post(
            "http://localhost:4000/api/analyze/",
            data=data,
            timeout=30
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            html = result.get('response', '')
            
            # Check for lab visualization
            if 'lab-visualization-section' in html:
                print("✅ Lab visualization found!")
            else:
                print("❌ No lab visualization")
                
            # Check for lab keywords in response
            lab_keywords = ['hemoglobin', 'platelets', 'wbc', 'lab']
            found_keywords = [kw for kw in lab_keywords if kw.lower() in html.lower()]
            print(f"Lab keywords found: {found_keywords}")
            
            print("Response preview:", html[:300])
            
        else:
            print(f"Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection refused - server not running")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    simple_lab_test()