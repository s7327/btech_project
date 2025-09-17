import requests
import json

# Simple test
lab_data = {
    'HEMOGLOBIN': [14.90, [13.0, 17.0]],
    'EOSINOPHILS': [7.90, [1.0, 6.0]]
}

payload = {'lab_data': lab_data, 'patient_name': 'MR. AYAN JAIN'}

try:
    response = requests.post('http://localhost:5001/create-from-data', json=payload, timeout=10)
    print('Status:', response.status_code)
    if response.status_code == 200:
        result = response.json()
        print('Tests:', result.get('extracted_tests', 'N/A'))
        print('Chart:', result.get('chart_filename', 'N/A'))
        print('Success!')
    else:
        print('Error:', response.text)
except Exception as e:
    print('Exception:', e)