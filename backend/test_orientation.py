#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from lab_report_visualizer import LabReportVisualizer

# Create test data
test_data = {
    "HEMOGLOBIN": (14.5, (13.0, 17.0)),
    "WBC COUNT": (7.2, (4.0, 11.0)), 
    "PLATELET COUNT": (320, (150.0, 450.0)),
    "RBC COUNT": (4.8, (4.5, 5.5)),
    "GLUCOSE": (95, (70.0, 110.0))
}

# Create visualizer
visualizer = LabReportVisualizer()

# Generate chart
output_path = "test_orientation_chart.png"
success = visualizer.create_visualization(test_data, output_path, "Test Patient")

if success:
    print(f"✅ Chart created: {output_path}")
    print("The chart should now be VERTICAL with:")
    print("- Test names on X-axis (horizontal, rotated 45°)")
    print("- Test values on Y-axis (vertical)")
    print("- Bars extending vertically upward")
else:
    print("❌ Failed to create chart")