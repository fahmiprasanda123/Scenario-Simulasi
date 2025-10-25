import simpy
import random
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# -----------------------------------------------------------------
# BAGIAN 1: PENCATATAN PARAMETER (DOKUMENTASI)
# -----------------------------------------------------------------
# Ini adalah bagian penting untuk 'Reprodusibilitas Ilmiah'

# A. Parameter Eksperimen
MASTER_SEED = 42            # Seed tetap untuk reprodusibilitas
NUM_REPLICATIONS = 30       # Jumlah replikasi (>= 20)
SIM_TIME = 480              # Waktu simulasi per replikasi (misal: 8 jam = 480 menit)

# B. Parameter Sistem (Studi Kasus: Antrian Bank)
ARRIVAL_RATE = 5.0          # (λ) Tingkat kedatangan: 5 pelanggan/menit
SERVICE_RATE_PER_TELLER = 6.0 # (μ) Tingkat layanan: 6 pelanggan/menit
# Rata-rata waktu antar kedatangan = 1 / 5.0 = 0.2 menit
# Rata-rata waktu layanan per teller = 1 / 6.0 = 0.167 menit

# C. Skenario Eksperimen (>= 3 Skenario)
# Kita akan membandingkan efek jumlah teller
SCENARIOS = {
    "Skenario 1 (1 Teller)": 1,
    "Skenario 2 (2 Teller)": 2,
    "Skenario 3 (3 Teller)": 3
}

# Inisialisasi generator bilangan acak dengan seed tetap
print(f"Memulai Eksperimen Simulasi dengan MASTER_SEED = {MASTER_SEED}")
random.seed(MASTER_SEED)


# -----------------------------------------------------------------
# BAGIAN 2: DESAIN MODEL SIMULASI (SimPy)
# -----------------------------------------------------------------

def source(env, arrival_rate, service_rate, bank_resource):
    """Proses generator kedatangan pelanggan"""
    customer_id = 0
    while True:
        # Hitung waktu antar-kedatangan (Distribusi Eksponensial)
        inter_arrival_time = random.expovariate(arrival_rate)
        yield env.timeout(inter_arrival_time)
        
        customer_id += 1
        # Buat proses baru untuk pelanggan
        env.process(customer(env, f'Pelanggan {customer_id}', bank_resource, service_rate))

def customer(env, name, bank_resource, service_rate):
    """Proses alur seorang pelanggan di bank"""
    arrival_time = env.now
    
    # Meminta sumber daya (teller)
    with bank_resource.request() as request:
        yield request  # Menunggu hingga teller tersedia
        
        # Teller tersedia, catat waktu tunggu
        wait_time = env.now - arrival_time
        
        # Simpan hasil waktu tunggu ke list global
        # (Ini adalah 'Response Variable' kita)
        replication_wait_times.append(wait_time)
        
        # Hitung waktu layanan (Distribusi Eksponensial)
        service_time = random.expovariate(service_rate)
        yield env.timeout(service_time)

# -----------------------------------------------------------------
# BAGIAN 3: PELAKSANAAN EKSPERIMEN (Desain Eksperimen 40%)
# -----------------------------------------------------------------
# Ini adalah inti dari Desain Eksperimen (DOE)

print(f"Menjalankan {NUM_REPLICATIONS} replikasi untuk {len(SCENARIOS)} skenario...")

# List untuk menyimpan semua hasil dari semua replikasi
all_results_data = []

# --- Loop Skenario ---
for scenario_name, num_tellers in SCENARIOS.items():
    
    print(f"\nMemproses: {scenario_name} (Teller = {num_tellers})")
    
    # --- Loop Replikasi ---
    for i in range(NUM_REPLICATIONS):
        
        # Penting: Reset list hasil untuk setiap replikasi baru
        replication_wait_times = []
        
        # Buat environment SimPy baru
        env = simpy.Environment()
        
        # Buat resource 'bank' dengan kapasitas sesuai skenario
        bank_resource = simpy.Resource(env, capacity=num_tellers)
        
        # Jalankan 'source'
        env.process(source(env, ARRIVAL_RATE, SERVICE_RATE_PER_TELLER, bank_resource))
        
        # Jalankan simulasi
        env.run(until=SIM_TIME)
        
        # Setelah 1 replikasi selesai, hitung statistiknya
        if replication_wait_times:
            avg_wait_time = np.mean(replication_wait_times)
            total_customers = len(replication_wait_times)
        else:
            avg_wait_time = 0
            total_customers = 0
            
        # Catat hasil dari replikasi ini
        all_results_data.append({
            "Skenario": scenario_name,
            "Replikasi": i + 1,
            "Jumlah Teller": num_tellers,
            "Rata-Rata Waktu Tunggu": avg_wait_time,
            "Jumlah Pelanggan Dilayani": total_customers
        })

print("\nEksperimen Selesai.")
print("-" * 40)

# -----------------------------------------------------------------
# BAGIAN 4: ANALISIS HASIL (Analisis 40%)
# -----------------------------------------------------------------
print("Memulai Analisis Hasil...")

# Konversi hasil ke DataFrame Pandas untuk analisis mudah
df_results = pd.DataFrame(all_results_data)

# Hitung statistik agregat per skenario
# Kita ingin tahu rata-rata dari "Rata-Rata Waktu Tunggu"
analysis_summary = df_results.groupby('Skenario')['Rata-Rata Waktu Tunggu'].agg(
    Mean='mean',
    StdDev='std',
    Count='count'
).reset_index()

# Hitung 95% Confidence Interval (CI)
# Rumus: Mean +/- (z * (StdDev / sqrt(Count)))
# Untuk n=30, kita bisa gunakan z=1.96
z_score = 1.96
analysis_summary['CI_Lower'] = analysis_summary['Mean'] - z_score * (analysis_summary['StdDev'] / np.sqrt(analysis_summary['Count']))
analysis_summary['CI_Upper'] = analysis_summary['Mean'] + z_score * (analysis_summary['StdDev'] / np.sqrt(analysis_summary['Count']))

print("\nHasil Analisis Statistik (Tabel Statistik Ringkasan):")
print(analysis_summary.to_string())
print("-" * 40)


# -----------------------------------------------------------------
# BAGIAN 5: VISUALISASI HASIL (Visualisasi 20%)
# -----------------------------------------------------------------
print("Membuat Visualisasi Hasil (Boxplot)...")

plt.figure(figsize=(12, 8))

# Gunakan Boxplot untuk membandingkan hasil 3 skenario
sns.boxplot(
    data=df_results,
    x='Skenario',
    y='Rata-Rata Waktu Tunggu',
    palette='viridis'
)

# Tambahkan stripplot untuk melihat sebaran data replikasi
sns.stripplot(
    data=df_results,
    x='Skenario',
    y='Rata-Rata Waktu Tunggu',
    color='black',
    alpha=0.5,
    jitter=0.1
)

plt.title(f'Analisis Grafik Hasil Simulasi: Waktu Tunggu vs Jumlah Teller\n({NUM_REPLICATIONS} Replikasi per Skenario)', fontsize=16)
plt.xlabel('Desain Skenario Eksperimen', fontsize=12)
plt.ylabel('Rata-Rata Waktu Tunggu Pelanggan (menit)', fontsize=12)
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Tampilkan plot
plt.tight_layout()
plt.show()

print("\nVisualisasi telah ditampilkan.")

# -----------------------------------------------------------------
# BAGIAN 6: INTERPRETASI HASIL
# -----------------------------------------------------------------
print("\n--- Interpretasi Singkat Hasil ---")
print("Berdasarkan tabel analisis dan grafik boxplot:")
print(f"1. {analysis_summary.loc[0, 'Skenario']}: Menghasilkan waktu tunggu rata-rata tertinggi ({analysis_summary.loc[0, 'Mean']:.2f} menit) dengan variabilitas (ketidakpastian) yang juga sangat tinggi, seperti terlihat pada boxplot yang panjang.")
print(f"2. {analysis_summary.loc[1, 'Skenario']}: Secara drastis mengurangi waktu tunggu rata-rata menjadi ({analysis_summary.loc[1, 'Mean']:.2f} menit). Variabilitas hasil antar replikasi juga jauh lebih kecil.")
print(f"3. {analysis_summary.loc[2, 'Skenario']}: Semakin mengurangi waktu tunggu rata-rata ({analysis_summary.loc[2, 'Mean']:.2f} menit), namun peningkatannya tidak sebesar dari 1 ke 2 teller.")
print("\nKesimpulan: Penambahan teller dari 1 ke 2 sangat efektif. Penambahan teller ke-3 mungkin tidak efisien dari segi biaya jika dibandingkan dengan pengurangan waktu tunggu yang didapat.")