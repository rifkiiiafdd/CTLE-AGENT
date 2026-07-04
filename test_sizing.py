from pygmid import Lookup as lk
import numpy as np

fet = lk('./simulation/nfet_03v3.mat')

L_val = 0.3
vds_val = 1.65
vsb_val = 0.0
target_gmid = 15.0

ft_rad = fet.lookup('GM_CGG', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
jd_val = fet.lookup('ID_W', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)

def to_float(val):
    if isinstance(val, (list, np.ndarray)):
        if np.ndim(val) > 0:
            return float(val[0])
        else:
            return float(val)
    return float(val)

print("ft_rad float: ", to_float(ft_rad))
print("jd_val float: ", to_float(jd_val))
