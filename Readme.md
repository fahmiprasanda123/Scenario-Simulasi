# 1. Buat lingkungan virtual di dalam folder proyek Anda
python3 -m venv venv

# 2. Aktifkan lingkungan tersebut
source venv/bin/activate

# 3. Sekarang, pip install akan menginstal paket hanya di dalam folder 'venv'
pip install simpy pandas matplotlib seaborn

# 4. Jika sudah selesai, nonaktifkan
deactivate


--- Interpretasi Singkat Hasil ---
Berdasarkan tabel analisis dan grafik boxplot:
1. Skenario 1 (1 Teller): Menghasilkan waktu tunggu rata-rata tertinggi (0.82 menit) dengan variabilitas (ketidakpastian) yang juga sangat tinggi, seperti terlihat pada boxplot yang panjang.
2. Skenario 2 (2 Teller): Secara drastis mengurangi waktu tunggu rata-rata menjadi (0.04 menit). Variabilitas hasil antar replikasi juga jauh lebih kecil.
3. Skenario 3 (3 Teller): Semakin mengurangi waktu tunggu rata-rata (0.00 menit), namun peningkatannya tidak sebesar dari 1 ke 2 teller.

Kesimpulan: Penambahan teller dari 1 ke 2 sangat efektif. Penambahan teller ke-3 mungkin tidak efisien dari segi biaya jika dibandingkan dengan pengurangan waktu tunggu yang didapat.