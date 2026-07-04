from pygmid import Lookup as lk
import numpy as np

fet = lk('./simulation/nfet_03v3.mat')

L_val = 0.18
vds_val = 0.9
vsb_val = 0.0
target_gmid = 15.0

id_total = fet.lookup('ID', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
id_w = fet.lookup('ID_W', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)

print("Type id_total: ", type(id_total))
print("id_total value: ", id_total)
print("id_w value: ", id_w)

# Mengkonversi ke float scalar jika bertipe array / list
id_total_scalar = float(id_total[0]) if isinstance(id_total, (list, np.ndarray)) else float(id_total)
id_w_scalar = float(id_w[0]) if isinstance(id_w, (list, np.ndarray)) else float(id_w)

print(f"ID total: {id_total_scalar:.3e} A")
print(f"ID_W lookup: {id_w_scalar:.3e}")
print(f"ID_total / W_default (5): {id_total_scalar / 5.0:.3e}")
print(f"ID_total / W_default_meters (5e-6): {id_total_scalar / 5e-6:.3e}")
