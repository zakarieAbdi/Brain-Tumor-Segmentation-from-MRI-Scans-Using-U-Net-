import requests
import io
import base64

def test_api():
    print("Testing /api/predict...")
    with open('scratch/test_scan.png', 'rb') as f:
        files = {'file': ('test_scan.png', f, 'image/png')}
        data = {
            'threshold': '0.5',
            'epochs': '100',
            'modality': 'T2'
        }
        resp = requests.post('http://127.0.0.1:8000/api/predict', files=files, data=data)
    
    if resp.status_code != 200:
        print("PREDICT ERROR:", resp.status_code, resp.text)
        return
        
    res_data = resp.json()
    print("Predict Success!")
    
    # Now test /api/report
    print("Testing /api/report...")
    report_data = {
        'case_id': 'NS-1234',
        'original_b64': res_data['images']['original'],
        'mask_b64': res_data['images']['mask'],
        'overlay_b64': res_data['images']['overlay'],
        'tumor_pct': res_data['tumor_percentage'],
        'tumor_pixels': res_data['tumor_pixels'],
        'brain_pixels': res_data['brain_pixels'],
        'tumor_severity': res_data['tumor_severity'],
        'confidence': res_data['confidence'],
        'interpretation': 'Test interpretation',
        'processing_time': 120,
        'alpha': 0.5
    }
    
    resp2 = requests.post('http://127.0.0.1:8000/api/report', data=report_data)
    if resp2.status_code != 200:
        print("REPORT ERROR:", resp2.status_code, resp2.text)
        return
        
    print("Report Success! Size:", len(resp2.content))

if __name__ == '__main__':
    test_api()
