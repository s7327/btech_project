"""
Test actual PDF upload to the Node.js backend
"""

import requests
import os

def test_pdf_upload():
    """Test uploading the AYAN JAIN PDF to the backend"""
    
    # Path to the test PDF
    pdf_path = r"c:\Users\Vedant\Desktop\btech_project\backend\test\data\05-versions-space.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ PDF not found at: {pdf_path}")
        return
    
    print("📄 Testing PDF upload to Node.js backend...")
    print(f"📁 File: {pdf_path}")
    
    try:
        with open(pdf_path, 'rb') as pdf_file:
            files = {'file': ('ayan_lab_report.pdf', pdf_file, 'application/pdf')}
            data = {'query': 'Analyze this lab report and create visualization'}
            
            response = requests.post(
                "http://localhost:4000/api/analyze/",
                files=files,
                data=data,
                timeout=60
            )
            
            print(f"📡 Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Upload successful!")
                
                # Check if visualization was created
                response_html = result.get('response', '')
                if 'lab-visualization-section' in response_html:
                    print("🎯 Lab visualization detected in response!")
                    
                    # Look for chart filename
                    import re
                    chart_match = re.search(r'data-chart="([^"]+)"', response_html)
                    if chart_match:
                        chart_filename = chart_match.group(1)
                        print(f"📊 Chart filename: {chart_filename}")
                        
                        # Test chart URL
                        chart_url = f"http://localhost:4000/api/analyze/lab-chart/{chart_filename}"
                        chart_response = requests.get(chart_url)
                        print(f"📈 Chart accessible: {'✅' if chart_response.status_code == 200 else '❌'}")
                    else:
                        print("❌ No chart filename found")
                        
                else:
                    print("❌ No lab visualization in response")
                    print("Response preview:", response_html[:200] + "...")
            else:
                print(f"❌ Upload failed: {response.text}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_pdf_upload()