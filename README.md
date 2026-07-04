# CTLE 2-Stage Component Calculator & Transistor Sizing Tool

Kalkulator komponen untuk rangkaian **Continuous-Time Linear Equalizer (CTLE) 2-stage dengan source degeneration** terintegrasi dengan **Transistor Sizing (metodologi $g_m/I_d$)**. Aplikasi ini dirancang menggunakan HTML, CSS, dan JavaScript modern di sisi antarmuka (UI) bernuansa *glassmorphic dark mode* premium, serta ditenagai oleh Flask Server Python di sisi backend untuk melakukan transistor lookup.

---

## 📝 Teori dan Cara Kerja Program

### 1. Pembagian Gain & Kalkulasi Sirkuit CTLE
Total penguatan AC ($A_{AC}$) dan DC ($A_{DC}$) dalam desibel (dB) dibagi rata ke dalam 2 stage:
$$\text{Gain Stage (dB)} = \frac{\text{Total Gain (dB)}}{2}$$

Lalu dikonversi ke magnitudo (Volt/Volt):
$$A_v = 10^{\left(\frac{A_{AC,\text{stage,dB}}}{20}\right)}$$
$$A_{DC,\text{stage}} = 10^{\left(\frac{A_{DC,\text{stage,dB}}}{20}\right)}$$

Berdasarkan parameter tersebut, komponen rangkaian per stage dihitung menggunakan rumus:
*   **Second Pole ($f_{p2}$):** $f_{p2} = \text{factor}_1 \times f_{nyquist}$
*   **Drain Resistor ($R_d$):** $R_d = \frac{1}{2\pi \times f_{p2} \times C_L}$
*   **Transconductance ($g_m$):** $g_m = \frac{A_v}{R_d}$
*   **Source Degeneration Resistor ($R_s$):** $R_s = \frac{2}{g_m \times A_{DC,\text{stage}}} \times (g_m \times R_d - A_{DC,\text{stage}})$
*   **Source Degeneration Capacitor ($C_s$):** $C_s = \frac{1}{2\pi \times R_s \times f_{zero}}$

---

### 2. Transistor Sizing (Metodologi $g_m/I_d$)
Dengan memanfaatkan pustaka `pygmid` dan data simulasi teknologi (`nfet_01v8.mat`), program menentukan dimensi optimal transistor NMOS differential pair per stage dengan alur berikut:
1.  **Arus Drain ($I_d$):** Berdasarkan nilai $g_m$ yang dihitung di sirkuit dan target rasio $g_m/I_d$ yang diinput pengguna:
    $$I_d = \frac{g_m}{g_m/I_d}$$
2.  **Pemilihan Panjang Channel ($L$):** Program memeriksa seluruh panjang channel $L$ yang tersedia pada file model `.mat`. Model mencocokkan nilai $L$ terbesar yang menghasilkan nilai frekuensi transit ($f_T$) yang memenuhi batas minimum:
    $$f_T \ge f_{nyquist} \times factor_1$$
    *(Di mana $f_T = \frac{g_m}{2\pi \times C_{gg}}$)*. Jika tidak ada panjang channel yang memenuhi batas frekuensi tersebut, program akan memilih $L$ terkecil demi kestabilan performa kecepatan maksimal.
3.  **Kerapatan Arus ($J_d$):** Berdasarkan $g_m/I_d$ dan $L$ optimal, program me-lookup nilai kerapatan arus per unit width ($J_d = I_d/W$, atau `ID_W` pada model).
4.  **Lebar Transistor ($W$):** Dihitung dari perbandingan arus drain total dengan kerapatan arusnya:
    $$W = \frac{I_d}{J_d}$$

---

## 🚀 Cara Menjalankan Program

### Metode 1: Menggunakan Web UI Interaktif (Sangat Direkomendasikan)
Karena fitur Transistor Sizing memerlukan kalkulasi pencarian (lookup) matrix model `.mat` menggunakan pustaka Python `pygmid`, aplikasi web sekarang ditenagai oleh server backend Flask lokal di port `8080`.

1.  Pastikan semua dependensi Python terinstall:
    ```bash
    pip install Flask pygmid numpy scipy matplotlib
    ```
2.  Buka terminal pada direktori proyek Anda (`d:\Campus\Chipathon`), lalu jalankan server Flask:
    ```bash
    python app.py
    ```
3.  Buka browser web Anda dan kunjungi halaman: **[http://localhost:8080](http://localhost:8080)**
4.  Masukkan spesifikasi parameter CTLE dan parameter bias transistor, lalu tekan **Calculate Components & Size NFET**. Hasil visual sirkuit dan sizing nfet akan muncul secara simultan.

### Metode 2: Menggunakan Command Line (CLI Python)
Jika Anda hanya ingin melakukan kalkulasi dalam format CLI teks di terminal:
1.  Buka terminal pada direktori proyek Anda.
2.  Jalankan perintah berikut:
    ```bash
    python ctle_calc.py
    ```
3.  Masukkan nilai yang Anda inginkan (misal Nyquist freq, target gm/Id, bias Vds, Vsb) pada prompt terminal secara langkah demi langkah.
