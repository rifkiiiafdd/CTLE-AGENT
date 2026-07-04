import math

def calculate_ctle_test():
    # Input parameter uji (Default dari UI)
    f_nyquist = 5.0 * 1e9    # 5 GHz
    f_zero = 1.0 * 1e9       # 1 GHz
    c_l = 50.0 * 1e-12       # 50 pF
    a_ac_total = 20.0        # 20 dB
    a_dc_total = 6.0         # 6 dB
    factor_1 = 1.0

    print("--- VERIFIKASI KALKULASI CTLE ---")
    print(f"f_nyquist: {f_nyquist/1e9} GHz")
    print(f"f_zero: {f_zero/1e9} GHz")
    print(f"C_L: {c_l/1e-12} pF")
    print(f"A_AC (Total): {a_ac_total} dB")
    print(f"A_DC (Total): {a_dc_total} dB")
    print(f"factor_1: {factor_1}")

    # 1. Bagi penguatan ke 2 stage
    a_ac_stage_db = a_ac_total / 2
    a_dc_stage_db = a_dc_total / 2
    print(f"A_AC Stage (dB): {a_ac_stage_db} dB")
    print(f"A_DC Stage (dB): {a_dc_stage_db} dB")

    # 2. Konversi ke rasio linear (V/V)
    a_v = 10 ** (a_ac_stage_db / 20)           # 10^(10/20) = 3.162 V/V
    a_dc_stage = 10 ** (a_dc_stage_db / 20)    # 10^(3/20) = 1.413 V/V
    print(f"A_v (linear): {a_v:.6f} V/V")
    print(f"A_DC Stage (linear): {a_dc_stage:.6f} V/V")

    # 3. Hitung f_p2
    f_p2 = factor_1 * f_nyquist
    print(f"f_p2: {f_p2/1e9} GHz")

    # 4. Rd = 1 / (2 * pi * fp2 * C_L)
    r_d = 1 / (2 * math.pi * f_p2 * c_l)
    print(f"R_d: {r_d:.6f} Ohm")

    # 5. gm = Av / Rd
    g_m = a_v / r_d
    print(f"g_m: {g_m*1000:.6f} mS")

    # 6. Rs = 2 / (gm * A_DC) * (gm * Rd - A_DC)  => (gm * Rd) = Av
    r_s = (2 / (g_m * a_dc_stage)) * (a_v - a_dc_stage)
    print(f"R_s: {r_s:.6f} Ohm")

    # 7. Cs = 1 / (2 * pi * Rs * fz)
    c_s = 1 / (2 * math.pi * r_s * f_zero)
    print(f"C_s: {c_s/1e-12} pF")

if __name__ == "__main__":
    calculate_ctle_test()
