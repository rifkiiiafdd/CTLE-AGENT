import urllib.request
import json

url = 'http://127.0.0.1:8080/calculate'
headers = {'Content-Type': 'application/json'}
data = {
    'f_nyquist': 5.0e9,
    'f_zero': 1.0e9,
    'c_l': 50.0e-12,
    'a_ac': 20.0,
    'a_dc': 6.0,
    'factor_1': 1.0,
    'target_gmid': 15.0,
    'vds_val': 0.9,
    'vsb_val': 0.0
}

req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers)
try:
    with urllib.request.urlopen(req) as response:
        res = json.loads(response.read().decode('utf-8'))
        print("API Response:")
        print(json.dumps(res, indent=2))
except Exception as e:
    print("API Error: ", str(e))
