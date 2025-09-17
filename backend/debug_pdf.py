"""
Debug script to see the actual PDF content and test extraction
"""

import pdfplumber
import os

def debug_pdf_content():
    # Look for any PDF files in the test data
    test_pdf_path = "test/data/05-versions-space.pdf"
    
    if not os.path.exists(test_pdf_path):
        print("❌ No test PDF found. Please provide the path to AYAN JAIN's PDF")
        return
    
    print("🔍 Analyzing PDF content...")
    
    try:
        with pdfplumber.open(test_pdf_path) as pdf:
            print(f"📄 PDF has {len(pdf.pages)} pages")
            
            all_text = ""
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    all_text += text + "\n"
                    print(f"\n📋 Page {page_num} content ({len(text)} chars):")
                    print("-" * 50)
                    print(text[:500])  # First 500 chars of each page
                    print("-" * 50)
            
            print(f"\n📊 Total text length: {len(all_text)} characters")
            
            # Test our extraction patterns
            import re
            
            patterns = [
                r'([A-Za-z][A-Za-z0-9\s\(\)\/\-\.]+?):\s*([\d\.]+)\s*[gμLdlfLpg/%]*',
                r'\*\s*([A-Za-z][A-Za-z0-9\s\(\)\/\-\.]+?):\s*([\d\.]+)\s*[gμLdlfLpg/%]*',
                r'([A-Z][A-Z\s]+)\s+([\d\.]+)',
            ]
            
            print("\n🔍 Testing extraction patterns:")
            for i, pattern in enumerate(patterns, 1):
                matches = re.findall(pattern, all_text, re.MULTILINE | re.IGNORECASE)
                print(f"Pattern {i}: {len(matches)} matches")
                for j, match in enumerate(matches[:3]):  # Show first 3 matches
                    print(f"  {j+1}: {match}")
                print()
    
    except Exception as e:
        print(f"❌ Error: {e}")

def test_manual_data():
    """
    Create a visualization with the known lab data from AYAN JAIN's report
    """
    print("\n🧪 Creating visualization with known data...")
    
    from lab_report_visualizer import LabReportVisualizer
    
    # Data from the Gemini analysis
    ayan_results = {
        "HEMOGLOBIN": (14.90, (13.0, 17.0)),
        "RBC COUNT": (4.96, (4.5, 5.5)),
        "HEMATOCRIT": (46.50, (41.0, 50.0)),
        "MCV": (93.80, (80.0, 100.0)),
        "MCH": (30.00, (27.0, 33.0)),
        "MCHC": (32.00, (32.0, 36.0)),
        "RDW": (12.00, (11.5, 14.5)),
        "TLC": (5.42, (4.0, 11.0)),
        "NEUTROPHILS": (61.30, (50.0, 70.0)),
        "LYMPHOCYTES": (24.70, (20.0, 40.0)),
        "EOSINOPHILS": (7.90, (1.0, 6.0)),  # Abnormal
        "MONOCYTES": (5.70, (2.0, 8.0)),
        "BASOPHILS": (0.40, (0.0, 2.0)),
        "PLATELET COUNT": (289.00, (150.0, 450.0)),
        "MPV": (9.10, (7.5, 11.5)),
    }
    
    visualizer = LabReportVisualizer()
    
    # Test both create_visualization and analyze_report methods
    print("\n1. Testing create_visualization directly:")
    success1 = visualizer.create_visualization(
        ayan_results, 
        "ayan_manual_chart.png", 
        "MR. AYAN JAIN"
    )
    print(f"   Result: {'✅ Success' if success1 else '❌ Failed'}")
    
    print("\n2. Testing full analyze_report method:")
    # This would need an actual PDF file
    # For now, just show the structure
    print("   (Requires actual PDF file)")
    
    return success1

if __name__ == "__main__":
    print("🔧 Lab Report Debug Tool")
    print("=" * 40)
    
    # First try to analyze actual PDF
    debug_pdf_content()
    
    # Then test with manual data
    manual_success = test_manual_data()
    
    if manual_success:
        print("\n✅ Manual visualization works!")
        print("📁 Check ayan_manual_chart.png")
        print("\n💡 The issue is likely in PDF text extraction or pattern matching")
        print("   Need to see the actual PDF content to fix the regex patterns")
    else:
        print("\n❌ Manual visualization failed - there's a deeper issue")