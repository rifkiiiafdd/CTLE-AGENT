import math
import sys
import numpy as np

# Try importing pygmid for transistor sizing
PYGMID_AVAILABLE = False
try:
    from pygmid import Lookup as lk
    PYGMID_AVAILABLE = True
except ImportError:
    PYGMID_AVAILABLE = False

def to_float(val):
    if isinstance(val, (list, np.ndarray)):
        if np.ndim(val) > 0:
            return float(val[0])
        else:
            return float(val)
    return float(val)

def format_engineering(val, unit_type):
    if val is None or not math.isfinite(val):
        return "-"
    
    prefixes = [
        (1e12, 'T'),
        (1e9, 'G'),
        (1e6, 'M'),
        (1e3, 'k'),
        (1, ''),
        (1e-3, 'm'),
        (1e-6, 'u'),
        (1e-9, 'n'),
        (1e-12, 'p'),
        (1e-15, 'f')
    ]
    
    units = {
        'resistance': 'Ohm',
        'frequency': 'Hz',
        'capacitance': 'F',
        'transconductance': 'S',
        'current': 'A'
    }
    
    base_unit = units.get(unit_type, '')
    
    if abs(val) < 1e-18:
        return f"0 {base_unit}"
        
    for limit, prefix in prefixes:
        if abs(val) >= limit:
            scaled = val / limit
            return f"{scaled:.3f} {prefix}{base_unit}"
            
    # fallback to scientific
    return f"{val:.3e} {base_unit}"

def calc_ctle():
    print("=" * 60)
    print("      CTLE (2-Stage Source Degenerated) & Transistor Sizing CLI")
    print("=" * 60)
    
    try:
        # User manual input
        f_nyquist = float(input("Masukkan Nyquist Frequency (f_nyquist) dalam GHz: ")) * 1e9
        f_zero = float(input("Masukkan Zero Frequency (f_zero) dalam GHz: ")) * 1e9
        c_l = float(input("Masukkan Load Capacitance (C_L) dalam pF: ")) * 1e-12
        a_ac_total = float(input("Masukkan Total AC Gain (A_AC) dalam dB: "))
        a_dc_total = float(input("Masukkan Total DC Gain (A_DC) dalam dB: "))
        factor_1 = float(input("Masukkan factor_1 (untuk fp2 = factor_1 * f_nyquist) [default: 1.0]: ") or 1.0)
        
        if a_ac_total <= a_dc_total:
            print("\n🚨 WARNING: Total AC Gain harus lebih besar dibanding Total DC Gain untuk peaking boost CTLE!")
            confirm = input("Lanjutkan perhitungan? (y/n): ").strip().lower()
            if confirm != 'y':
                return

        # 1. Bagi penguatan ke 2 stage (dB)
        a_ac_stage_db = a_ac_total / 2
        a_dc_stage_db = a_dc_total / 2
        
        # 2. Rubah dB ke rasio magnitudo
        a_v = 10 ** (a_ac_stage_db / 20)           # AC gain/stage
        a_dc_stage = 10 ** (a_dc_stage_db / 20)    # DC gain/stage
        
        # 3. Hitung pole 2
        f_p2 = factor_1 * f_nyquist
        
        # 4. Rd = 1 / (2 * pi * fp2 * C_L)
        r_d = 1 / (2 * math.pi * f_p2 * c_l)
        
        # 5. gm = Av / Rd
        g_m = a_v / r_d
        
        # 6. Rs = 2 / (gm * A_DC) * (gm * Rd - A_DC)  => (gm * Rd) = Av
        r_s = (2 / (g_m * a_dc_stage)) * (a_v - a_dc_stage)
        
        # 7. Cs = 1 / (2 * pi * Rs * fz)
        c_s = 1 / (2 * math.pi * r_s * f_zero)
        
        # Tampilkan Hasil Sirkuit
        print("\n" + "=" * 55)
        print("          HASIL PERENCANAAN KOMPONEN")
        print("    (Identik untuk Stage 1 & Stage 2)")
        print("=" * 55)
        print(f"Detail Parameter Stage:")
        print(f"  - AC Gain per Stage  : {a_ac_stage_db:.2f} dB ({a_v:.3f} V/V)")
        print(f"  - DC Gain per Stage  : {a_dc_stage_db:.2f} dB ({a_dc_stage:.3f} V/V)")
        print(f"  - Second Pole (f_p2) : {format_engineering(f_p2, 'frequency')}")
        print("-" * 55)
        print(f"Nilai Rangkaian:")
        print(f"  - Rd (Drain Resistor)      : {format_engineering(r_d, 'resistance')} ({r_d:.4e} Ohm)")
        print(f"  - gm (Transconductance)    : {format_engineering(g_m, 'transconductance')} ({g_m:.4e} S)")
        print(f"  - Rs (Source Deg. Resistor): {format_engineering(r_s, 'resistance')} ({r_s:.4e} Ohm)")
        print(f"  - Cs (Source Deg. Capacitor): {format_engineering(c_s, 'capacitance')} ({c_s:.4e} F)")
        print("=" * 55)

        # 8. Transistor Sizing
        if not PYGMID_AVAILABLE:
            print("\n🚨 pygmid tidak terinstall atau ada library dependency yang kurang. Sizing dilewati.")
            return

        print("\n" + "=" * 55)
        print("         TRANSISTOR SIZING METODOLOGI gm/Id")
        print("=" * 55)
        target_gmid = float(input("Masukkan Target gm/Id untuk NMOS (nfet) [default: 15.0]: ") or 15.0)
        vds_val = float(input("Masukkan Drain-Source Bias Vds dalam Volt [default: 0.9]: ") or 0.9)
        vsb_val = float(input("Masukkan Source-Bulk Bias Vsb dalam Volt [default: 0.0]: ") or 0.0)

        # load mat
        fet_model = None
        try:
            fet_model = lk('./simulation/nfet_03v3.mat')
        except Exception as e:
            print(f"\n🚨 Gagal memuat file simulation/nfet_03v3.mat. Pastikan file tersebut tersedia. Error: {e}")
            return

        i_d = g_m / target_gmid
        l_list = fet_model['L']
        ft_threshold = f_nyquist * factor_1

        selected_L = None
        selected_fT = None
        selected_Jd = None

        # Scan L dari besar ke kecil untuk mencari L terbesar yang memenuhi fT >= ft_threshold
        for L_val in sorted(l_list, reverse=True):
            try:
                ft_rad = fet_model.lookup('GM_CGG', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                ft_hz = to_float(ft_rad) / (2.0 * np.pi)
                
                if ft_hz >= ft_threshold:
                    selected_L = L_val
                    selected_fT = ft_hz
                    jd_val = fet_model.lookup('ID_W', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                    selected_Jd = to_float(jd_val)
                    break
            except Exception:
                continue

        # Jika tidak ada L yang memiliki fT >= threshold, pilih L terkecil (maximum speed)
        if selected_L is None:
            print("\n⚠️ Warning: Tidak ada L yang memenuhi threshold fT. Memilih L terkecil (maximum speed).")
            for L_val in sorted(l_list):
                try:
                    ft_rad = fet_model.lookup('GM_CGG', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                    ft_hz = to_float(ft_rad) / (2.0 * np.pi)
                    selected_L = L_val
                    selected_fT = ft_hz
                    jd_val = fet_model.lookup('ID_W', GM_ID=target_gmid, L=L_val, VDS=vds_val, VSB=vsb_val)
                    selected_Jd = to_float(jd_val)
                    break
                except Exception:
                    continue

        if selected_L is not None and selected_Jd is not None:
            w_val = i_d / selected_Jd
            print("\nHasil Sizing Transistor NMOS (nfet):")
            print(f"  - Drain Current (Id)      : {format_engineering(i_d, 'current')} ({i_d:.6e} A)")
            print(f"  - Selected Length (L)     : {selected_L:.3f} um")
            print(f"  - Transit Frequency (fT)  : {format_engineering(selected_fT, 'frequency')}")
            print(f"  - Current Density (Jd)    : {selected_Jd*1e6:.3f} uA/um ({selected_Jd:.6e} A/um)")
            print(f"  - Calculated Width (W)    : {w_val:.3f} um")
            print("=" * 55)
        else:
            print("\n🚨 Gagal melakukan sizing transistor. Periksa kecocokan parameter lookup.")
        
    except ValueError:
        print("\n❌ Input tidak valid! Pastikan Anda memasukkan angka.")
    except ZeroDivisionError:
        print("\n❌ Kesalahan pembagian dengan nol. Cek kembali parameter input Anda.")

if __name__ == "__main__":
    calc_ctle()
