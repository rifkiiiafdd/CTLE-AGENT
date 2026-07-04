from flask import Flask, request, jsonify, send_from_directory
import os
import math
import numpy as np
from pygmid import Lookup as lk

app = Flask(__name__, static_folder='.', static_url_path='')

# Load the nfet lookup table globally on startup to improve performance
FET_MODEL = None
try:
    FET_MODEL = lk('./simulation/nfet_03v3.mat')
    print("NFET lookup table loaded successfully.")
except Exception as e:
    print(f"Error loading NFET lookup table: {e}")

def to_float(val):
    if isinstance(val, (list, np.ndarray)):
        if np.ndim(val) > 0:
            return float(val[0])
        else:
            return float(val)
    return float(val)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json() or {}
    
    try:
        # 1. Parse inputs
        f_nyquist = float(data.get('f_nyquist', 5.0e9))
        f_zero = float(data.get('f_zero', 1.0e9))
        c_l = float(data.get('c_l', 50.0e-12))
        a_ac_total = float(data.get('a_ac', 20.0)) # in dB
        a_dc_total = float(data.get('a_dc', 6.0))   # in dB
        factor_1 = float(data.get('factor_1', 1.0))
        
        target_gmid = float(data.get('target_gmid', 15.0))
        vds_val = float(data.get('vds_val', 0.9))
        vsb_val = float(data.get('vsb_val', 0.0))

        # Validation: AC gain must be greater than DC gain for peaking boost
        if a_ac_total <= a_dc_total:
            return jsonify({
                'success': False,
                'message': "Total AC Gain (A_AC) must be greater than Total DC Gain (A_DC) for CTLE peaking boost."
            }), 400

        # 2. Divide gain into 2 stages
        a_ac_stage_db = a_ac_total / 2
        a_dc_stage_db = a_dc_total / 2

        # Convert dB to ratio (V/V)
        a_v = 10.0 ** (a_ac_stage_db / 20.0) # Av (AC gain per stage)
        a_dc_stage = 10.0 ** (a_dc_stage_db / 20.0) # DC gain per stage

        # 3. Component calculations
        # fp2 = factor_1 * f_nyquist
        f_p2 = factor_1 * f_nyquist

        # Rd = 1 / (2 * pi * fp2 * C_L)
        r_d = 1.0 / (2.0 * math.pi * f_p2 * c_l)

        # gm = Av / Rd
        g_m = a_v / r_d

        # Rs = (2 / (gm * A_DC)) * (gm * Rd - A_DC)
        r_s = (2.0 / (g_m * a_dc_stage)) * (a_v - a_dc_stage)

        # Cs = 1 / (2 * pi * Rs * fz)
        c_s = 1.0 / (2.0 * math.pi * r_s * f_zero)

        # 4. Transistor sizing via pygmid
        selected_L = None
        selected_fT = None
        selected_Jd = None
        i_d = None
        w_val = None
        sizing_msg = "Sizing successful"

        if FET_MODEL is not None:
            # Id = gm / (gm/Id)
            i_d = g_m / target_gmid
            l_list = FET_MODEL['L']
            ft_threshold = f_nyquist * factor_1
            
            # Cari L terbesar yang memenuhi fT >= ft_threshold
            # Scan L dari besar ke kecil
            for L_val in sorted(l_list, reverse=True):
                try:
                    ft_rad = FET_MODEL.lookup('GM_CGG', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                    ft_hz = to_float(ft_rad) / (2.0 * np.pi)
                    
                    if ft_hz >= ft_threshold:
                        selected_L = L_val
                        selected_fT = ft_hz
                        jd_val = FET_MODEL.lookup('ID_W', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                        selected_Jd = to_float(jd_val)
                        break
                except Exception:
                    continue
            
            # Jika tidak ada yang memenuhi fT, pilih L terkecil (maximum speed)
            if selected_L is None:
                sizing_msg = "Warning: No L satisfies the fT threshold. Selected shortest L for max speed."
                for L_val in sorted(l_list):
                    try:
                        ft_rad = FET_MODEL.lookup('GM_CGG', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                        ft_hz = to_float(ft_rad) / (2.0 * np.pi)
                        selected_L = L_val
                        selected_fT = ft_hz
                        jd_val = FET_MODEL.lookup('ID_W', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                        selected_Jd = to_float(jd_val)
                        break
                    except Exception:
                        continue
            
            if selected_L is not None and selected_Jd is not None:
                # W = Id / Jd
                w_val = i_d / selected_Jd
            else:
                sizing_msg = "Error: Sizing lookup failed for all channel lengths."
        else:
            sizing_msg = "Error: NFET simulation mat file not loaded on server."

        # 5. Pack response
        response = {
            'success': True,
            'message': sizing_msg,
            'rD': r_d,
            'gM': g_m,
            'rS': r_s,
            'cS': c_s,
            'aAcStageDb': a_ac_stage_db,
            'aAvStage': a_v,
            'aDcStageDb': a_dc_stage_db,
            'aDcStage': a_dc_stage,
            'fP2': f_p2,
            'iD': i_d if i_d is not None else 0,
            'selected_L': selected_L if selected_L is not None else 0,
            'selected_fT': selected_fT if selected_fT is not None else 0,
            'selected_Jd': selected_Jd if selected_Jd is not None else 0,
            'w_val': w_val if w_val is not None else 0
        }
        return jsonify(response)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f"Calculation error: {str(e)}"
        }), 500

if __name__ == '__main__':
    # Run the server on port 8080
    app.run(host='0.0.0.0', port=8080, debug=True)
