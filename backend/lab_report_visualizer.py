"""
Lab Report Visualization Module

This module extracts test data from PDF lab reports and generates
color-coded matplotlib visualizations for better patient report analysis.

Author: Generated for btech_project
Date: September 17, 2025
"""

import pdfplumber
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import re
import os
from typing import Dict, Tuple, List, Optional
import numpy as np


class LabReportVisualizer:
    """
    A class to extract lab data from PDFs and create visualizations.
    """
    
    def __init__(self):
        # Configure matplotlib for better visuals
        plt.style.use('default')
        self.figure_size = (12, 8)
        self.dpi = 300
        
    def extract_lab_results(self, pdf_path: str) -> Dict[str, Tuple[float, Tuple[float, float]]]:
        """
        Extracts test names, values, and reference ranges from a PDF.
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            Dict: { "TestName": (value, (ref_low, ref_high)), ... }
        """
        results = {}
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                all_text = ""
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        all_text += text + "\n"
                
                print(f"Extracted PDF text length: {len(all_text)}")
                
                # Debug: Print first 1000 characters to see the format
                print("PDF text sample:")
                print(all_text[:1000])
                print("="*50)
                
                # Known reference ranges for common lab tests
                reference_ranges = {
                    "HEMOGLOBIN": (13.0, 17.0), "HB": (13.0, 17.0),
                    "RBC COUNT": (4.5, 5.5), "HEMATOCRIT": (41.0, 50.0),
                    "HCT": (41.0, 50.0), "PCV": (41.0, 50.0),
                    "MCV": (80.0, 100.0), "MCH": (27.0, 33.0),
                    "MCHC": (32.0, 36.0), "RDW": (11.5, 14.5),
                    "TLC": (4.0, 11.0), "TOTAL LEUKOCYTE COUNT": (4.0, 11.0),
                    "NEUTROPHILS": (50.0, 70.0), "LYMPHOCYTES": (20.0, 40.0),
                    "EOSINOPHILS": (1.0, 6.0), "MONOCYTES": (2.0, 8.0),
                    "BASOPHILS": (0.0, 2.0), "PLATELET COUNT": (150.0, 450.0),
                    "MPV": (7.5, 11.5),
                }
                
                # Try to extract values and match with known reference ranges
                # Updated patterns for the actual PDF format
                patterns = [
                    # Pattern for lines like "Hb (HEMOGLOBIN): 14.90 g/dl" or "HEMOGLOBIN: 14.90 g/dl"
                    r'([A-Za-z][A-Za-z0-9\s\(\)\/\-\.]+?):\s*([\d\.]+)\s*[gμLdlfLpg/%]*',
                    # Pattern for lines that might have asterisks
                    r'\*\s*([A-Za-z][A-Za-z0-9\s\(\)\/\-\.]+?):\s*([\d\.]+)\s*[gμLdlfLpg/%]*',
                    # Pattern for simple "TEST VALUE" format
                    r'([A-Z][A-Z\s]+)\s+([\d\.]+)',
                ]
                
                all_matches = []
                for i, pattern in enumerate(patterns):
                    matches = re.findall(pattern, all_text, re.MULTILINE | re.IGNORECASE)
                    print(f"Pattern {i+1} found {len(matches)} matches")
                    all_matches.extend(matches)
                
                print(f"Total potential matches found: {len(all_matches)}")
                for i, match in enumerate(all_matches[:10]):  # Show first 10 matches
                    print(f"  Match {i+1}: {match}")
                
                for match in all_matches:
                    try:
                        test_name = match[0].strip().upper()
                        value = float(match[1])
                        
                        # Clean up test name
                        test_name = re.sub(r'\s+', ' ', test_name)
                        test_name = test_name.strip('():')
                        
                        # Skip if already extracted
                        if test_name in results:
                            continue
                        
                        # Try to find matching reference range
                        ref_range = None
                        for known_test, range_val in reference_ranges.items():
                            if known_test in test_name or test_name in known_test:
                                ref_range = range_val
                                break
                        
                        if ref_range and 0 <= value <= 10000:
                            results[test_name] = (value, ref_range)
                            print(f"Extracted with known range: {test_name} = {value} ({ref_range[0]}-{ref_range[1]})")
                        else:
                            print(f"No reference range found for: {test_name} = {value}")
                            
                    except (ValueError, IndexError) as e:
                        print(f"Error parsing value match {match}: {e}")
                        continue
                
                print(f"Total extracted results: {len(results)}")
                for test, (val, ref) in results.items():
                    print(f"  {test}: {val} ({ref[0]}-{ref[1]})")
                
                # If we still don't have results, try a more aggressive approach
                if len(results) == 0:
                    print("No results from regex patterns, trying line-by-line analysis...")
                    results = self._extract_from_lines(all_text)
                    
        except Exception as e:
            print(f"Error extracting from PDF: {e}")
            
        return results
    
    def _extract_from_lines(self, text: str) -> Dict[str, Tuple[float, Tuple[float, float]]]:
        """
        Fallback method to extract data line by line
        """
        results = {}
        lines = text.split('\n')
        
        # Known reference ranges
        reference_ranges = {
            "HEMOGLOBIN": (13.0, 17.0), "HB": (13.0, 17.0), "HGB": (13.0, 17.0),
            "RBC COUNT": (4.5, 5.5), "RBC": (4.5, 5.5),
            "HEMATOCRIT": (41.0, 50.0), "HCT": (41.0, 50.0), "PCV": (41.0, 50.0),
            "MCV": (80.0, 100.0), "MCH": (27.0, 33.0), "MCHC": (32.0, 36.0),
            "RDW": (11.5, 14.5), "TLC": (4.0, 11.0), "WBC": (4.0, 11.0),
            "TOTAL LEUKOCYTE COUNT": (4.0, 11.0), "WHITE BLOOD CELL": (4.0, 11.0),
            "NEUTROPHILS": (50.0, 70.0), "LYMPHOCYTES": (20.0, 40.0),
            "EOSINOPHILS": (1.0, 6.0), "MONOCYTES": (2.0, 8.0),
            "BASOPHILS": (0.0, 2.0), "PLATELET COUNT": (150.0, 450.0),
            "PLATELETS": (150.0, 450.0), "MPV": (7.5, 11.5),
            "GLUCOSE": (70.0, 100.0), "CHOLESTEROL": (150.0, 200.0),
            "CREATININE": (0.7, 1.3), "UREA": (15.0, 45.0), "BUN": (7.0, 20.0),
        }
        
        print("Line-by-line analysis:")
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or len(line) < 5:
                continue
                
            # Look for lines that contain test names and values
            if ':' in line and any(char.isdigit() for char in line):
                # Try to extract test name and value
                parts = line.split(':')
                if len(parts) >= 2:
                    test_part = parts[0].strip('* ')
                    value_part = parts[1].strip()
                    
                    # Extract numeric value (first number found)
                    value_match = re.search(r'(\d+\.?\d*)', value_part)
                    if value_match:
                        try:
                            value = float(value_match.group(1))
                            test_name = test_part.upper().strip()
                            
                            # Clean test name - remove parentheses content and extra spaces
                            test_name = re.sub(r'\([^)]*\)', '', test_name).strip()
                            test_name = re.sub(r'\s+', ' ', test_name)
                            
                            # Skip non-lab values (like dates, IDs)
                            if any(skip_word in test_name for skip_word in ['DATE', 'TIME', 'UHID', 'LAB NO', 'PATIENT', 'GENDER', 'AGE']):
                                continue
                            
                            # Find reference range
                            ref_range = None
                            for known_test, range_val in reference_ranges.items():
                                if (known_test in test_name or 
                                    test_name in known_test or 
                                    any(word in known_test for word in test_name.split()) or
                                    any(word in test_name for word in known_test.split())):
                                    ref_range = range_val
                                    print(f"  Matched '{test_name}' with '{known_test}'")
                                    break
                            
                            if ref_range and 0 < value < 10000:
                                results[test_name] = (value, ref_range)
                                print(f"  Line {line_num}: {test_name} = {value} ({ref_range[0]}-{ref_range[1]})")
                            elif 0 < value < 10000:
                                print(f"  Line {line_num}: {test_name} = {value} (no reference range)")
                                
                        except ValueError:
                            continue
            
            # Also try to find patterns like "TEST NAME VALUE UNIT"
            elif any(char.isdigit() for char in line) and len(line.split()) >= 2:
                words = line.split()
                for i, word in enumerate(words):
                    if re.match(r'\d+\.?\d*$', word):  # Found a number
                        try:
                            value = float(word)
                            if value > 0 and value < 10000:
                                # Try to construct test name from preceding words
                                test_words = words[:i]
                                if test_words:
                                    test_name = ' '.join(test_words).upper().strip('*')
                                    
                                    # Find reference range
                                    ref_range = None
                                    for known_test, range_val in reference_ranges.items():
                                        if (known_test in test_name or 
                                            any(word in known_test for word in test_name.split())):
                                            ref_range = range_val
                                            break
                                    
                                    if ref_range and test_name not in results:
                                        results[test_name] = (value, ref_range)
                                        print(f"  Line {line_num} (pattern): {test_name} = {value} ({ref_range[0]}-{ref_range[1]})")
                        except ValueError:
                            continue
        
        return results
    
    def _extract_from_tables(self, pdf) -> Dict[str, Tuple[float, Tuple[float, float]]]:
        """
        Attempts to extract lab data from tables in the PDF.
        """
        results = {}
        
        try:
            for page in pdf.pages:
                tables = page.extract_tables()
                for table in tables:
                    if table and len(table) > 1:
                        for row in table[1:]:  # Skip header
                            if len(row) >= 3:
                                try:
                                    test_name = str(row[0]).strip() if row[0] else ""
                                    value_str = str(row[1]).strip() if row[1] else ""
                                    range_str = str(row[2]).strip() if row[2] else ""
                                    
                                    if test_name and value_str and range_str:
                                        value = float(value_str)
                                        
                                        # Parse range like "13-17" or "13.0 - 17.0"
                                        range_match = re.search(r'([\d\.]+)[\s\-]+([\d\.]+)', range_str)
                                        if range_match:
                                            ref_low = float(range_match.group(1))
                                            ref_high = float(range_match.group(2))
                                            
                                            if ref_low < ref_high:
                                                results[test_name] = (value, (ref_low, ref_high))
                                                
                                except (ValueError, AttributeError):
                                    continue
                                    
        except Exception as e:
            print(f"Error extracting from tables: {e}")
            
        return results
    
    def get_color(self, value: float, ref_range: Tuple[float, float]) -> str:
        """
        Returns color based on value and reference range.
        
        Args:
            value (float): Test value
            ref_range (Tuple[float, float]): (low, high) reference range
            
        Returns:
            str: Color code ("green", "orange", "red")
        """
        low, high = ref_range
        margin = 0.1 * (high - low)  # 10% margin
        
        if low <= value <= high:
            return "green"
        elif (low - margin) <= value < low or high < value <= (high + margin):
            return "orange"
        else:
            return "red"
    
    def create_visualization(self, results: Dict[str, Tuple[float, Tuple[float, float]]], 
                           output_path: str, patient_name: str = "Patient") -> bool:
        """
        Creates a vertical bar chart visualization of lab results.
        
        Args:
            results (Dict): Lab results dictionary
            output_path (str): Path to save the PNG file
            patient_name (str): Patient name for the title
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not results:
            print("No lab results to visualize")
            return False
        
        try:
            # Prepare data
            test_names = list(results.keys())
            values = [results[test][0] for test in test_names]
            ref_ranges = [results[test][1] for test in test_names]
            colors = [self.get_color(val, ref) for val, ref in zip(values, ref_ranges)]
            
            # Calculate figure width based on number of tests
            fig_width = max(10, len(test_names) * 1.2 + 2)
            
            # Create figure
            fig, ax = plt.subplots(figsize=(fig_width, 8))
            
            # Create vertical bar chart
            x_positions = np.arange(len(test_names))
            bars = ax.bar(x_positions, values, color=colors, 
                         edgecolor='black', linewidth=0.8, alpha=0.8)
            
            # Customize appearance
            ax.set_xticks(x_positions)
            ax.set_xticklabels(test_names, fontsize=10, rotation=45, ha='right')
            ax.set_ylabel("Test Value", fontsize=12, fontweight='bold')
            ax.set_title(f"{patient_name} - Lab Report Analysis (Color Coded)", 
                        fontsize=16, fontweight='bold', pad=20)
            
            # Add grid
            ax.grid(axis='y', linestyle='--', alpha=0.7, color='gray')
            ax.set_axisbelow(True)
            
            # Annotate bars with values and reference ranges
            for i, (bar, value, ref_range) in enumerate(zip(bars, values, ref_ranges)):
                ref_low, ref_high = ref_range
                
                # Position annotation above the bar
                bar_height = bar.get_height()
                y_pos = bar_height + (max(values) * 0.02)  # Slight offset above bar
                
                # Create annotation text
                annotation = f"{value:.1f}\n({ref_low:.1f}-{ref_high:.1f})"
                
                ax.text(bar.get_x() + bar.get_width()/2, y_pos, annotation,
                       ha='center', va='bottom', fontsize=9, fontweight='bold',
                       bbox=dict(boxstyle="round,pad=0.3", facecolor='white', 
                               alpha=0.8, edgecolor='gray'))
            
            # Add legend
            legend_elements = [
                patches.Patch(color='green', label='Normal Range'),
                patches.Patch(color='orange', label='Slightly Abnormal (±10%)'),
                patches.Patch(color='red', label='Abnormal')
            ]
            ax.legend(handles=legend_elements, loc='upper right', 
                     bbox_to_anchor=(0.98, 0.98), fontsize=10)
            
            # Add reference range visualization (background bars)
            for i, ref_range in enumerate(ref_ranges):
                ref_low, ref_high = ref_range
                ax.bar(i, ref_high - ref_low, bottom=ref_low, width=0.6, 
                       color='lightgray', alpha=0.3, edgecolor='gray', linewidth=0.5)
            
            # Adjust layout and styling
            plt.tight_layout()
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            
            # Save the plot
            plt.savefig(output_path, dpi=self.dpi, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
            plt.close()
            
            print(f"Visualization saved successfully to: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error creating visualization: {e}")
            return False
    
    def analyze_report(self, pdf_path: str, output_path: str, 
                      patient_name: str = "Patient") -> Dict:
        """
        Complete analysis pipeline: extract data and create visualization.
        
        Args:
            pdf_path (str): Path to PDF lab report
            output_path (str): Path to save visualization
            patient_name (str): Patient name
            
        Returns:
            Dict: Analysis results including extracted data and file paths
        """
        print(f"Analyzing lab report: {pdf_path}")
        
        # Extract lab results
        results = self.extract_lab_results(pdf_path)
        
        if not results:
            return {
                "success": False,
                "message": "No lab data found in PDF",
                "extracted_tests": 0,
                "visualization_path": None
            }
        
        print(f"Extracted {len(results)} test results")
        
        # Create visualization
        viz_success = self.create_visualization(results, output_path, patient_name)
        
        # Analyze abnormal results
        abnormal_results = []
        for test_name, (value, ref_range) in results.items():
            color = self.get_color(value, ref_range)
            if color != "green":
                abnormal_results.append({
                    "test": test_name,
                    "value": value,
                    "reference_range": ref_range,
                    "status": "slightly abnormal" if color == "orange" else "abnormal"
                })
        
        return {
            "success": viz_success,
            "message": "Analysis completed successfully" if viz_success else "Visualization failed",
            "extracted_tests": len(results),
            "abnormal_tests": len(abnormal_results),
            "visualization_path": output_path if viz_success else None,
            "results": results,
            "abnormal_results": abnormal_results
        }


def main():
    """
    Example usage of the LabReportVisualizer
    """
    # Initialize visualizer
    visualizer = LabReportVisualizer()
    
    # Example usage
    pdf_path = "test/data/sample_lab_report.pdf"  # Replace with actual path
    output_path = "uploads/lab_analysis_chart.png"
    patient_name = "John Doe"
    
    # Run analysis
    results = visualizer.analyze_report(pdf_path, output_path, patient_name)
    
    print("\n" + "="*50)
    print("LAB REPORT ANALYSIS RESULTS")
    print("="*50)
    print(f"Success: {results['success']}")
    print(f"Message: {results['message']}")
    print(f"Tests extracted: {results['extracted_tests']}")
    print(f"Abnormal tests: {results['abnormal_tests']}")
    if results['visualization_path']:
        print(f"Chart saved: {results['visualization_path']}")


if __name__ == "__main__":
    main()