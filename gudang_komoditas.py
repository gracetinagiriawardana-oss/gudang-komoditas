import csv
import datetime

# ==========================================
# TAHAP A: Analisis Suhu Gudang
# ==========================================

def ringkasan_suhu(daftar):
    """Mengembalikan tuple (minimum, maksimum, rata_rata) dari daftar suhu."""
    min_suhu = min(daftar)
    max_suhu = max(daftar)
    rata_suhu = sum(daftar) / len(daftar)
    return (min_suhu, max_suhu, rata_suhu)

def suhu_per_hari(daftar, per_hari=6):
    """Membagi daftar suhu menjadi list bersarang, satu list per hari menggunakan slicing."""
    hasil = []
    for i in range(0, len(daftar), per_hari):
        hasil.append(daftar[i:i + per_hari])
    return hasil

def suhu_melebihi(daftar, batas=30.0):
    """Mengembalikan daftar suhu yang melebihi batas menggunakan list comprehension."""
    return [s for s in daftar if s > batas]


# ==========================================
# TAHAP B: Analisis Batch dan Komoditas
# ==========================================

def ringkasan_jenis(data):
    """Mengembalikan dictionary ringkasan per jenis komoditas: jumlah, bobot, ka_rata."""
    ringkasan = {}
    for item in data:
        jenis = item['jenis']
        bobot = float(item['bobot'])
        ka = float(item['ka'])
        
        if jenis not in ringkasan:
            ringkasan[jenis] = {'jumlah': 0, 'bobot': 0.0, 'total_bobot_ka': 0.0}
        
        ringkasan[jenis]['jumlah'] += 1
        ringkasan[jenis]['bobot'] += bobot
        ringkasan[jenis]['total_bobot_ka'] += bobot * ka
        
    for jenis in ringkasan:
        total_bobot = ringkasan[jenis]['bobot']
        if total_bobot > 0:
            ringkasan[jenis]['ka_rata'] = ringkasan[jenis]['total_bobot_ka'] / total_bobot
        else:
            ringkasan[jenis]['ka_rata'] = 0.0
        del ringkasan[jenis]['total_bobot_ka']
        
    return ringkasan


# ==========================================
# TAHAP C: Manajemen Berkas (I/O & Log)
# ==========================================

def baca_suhu(nama_file):
    """Membaca berkas suhu.txt dan mengembalikan list float."""
    suhu_list = []
    try:
        with open(nama_file, 'r', encoding='utf-8') as f:
            for baris in f:
                baris = baris.strip()
                if baris:
                    suhu_list.append(float(baris))
    except FileNotFoundError:
        print(f"Berkas {nama_file} tidak ditemukan.")
    return suhu_list

def baca_batch(nama_file):
    """Membaca berkas komoditas.csv dan mengembalikan list dictionary."""
    batch_list = []
    try:
        with open(nama_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            header = next(reader, None)  # Lewati baris judul
            for row in reader:
                if not row or len(row) < 5:
                    continue
                try:
                    batch_id = row[0].strip()
                    jenis = row[1].strip().lower()
                    varietas = row[2].strip()
                    bobot = float(row[3].strip())
                    ka = float(row[4].strip())
                    batch_list.append({
                        'batch_id': batch_id,
                        'jenis': jenis,
                        'varietas': varietas,
                        'bobot': bobot,
                        'ka': ka
                    })
                except ValueError as e:
                    pesan_error = f"Baris data rusak dilewati ({row}): {e}"
                    print(pesan_error)
                    catat_log("log_gudang.txt", pesan_error)
    except FileNotFoundError:
        print(f"Berkas {nama_file} tidak ditemukan.")
    return batch_list

def tulis_laporan(nama_file, baris_data):
    """Menulis laporan ke CSV dengan format kolom yang ditentukan."""
    header = [
        "batch_id", "jenis", "varietas", "bobot_awal_kg", "ka_awal",
        "kategori", "bobot_akhir_kg", "air_teruapkan_kg", "biaya_rp"
    ]
    try:
        with open(nama_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            for row in baris_data:
                formatted_row = [
                    row[0], row[1], row[2],
                    round(float(row[3]), 1),
                    round(float(row[4]), 1),
                    row[5],
                    round(float(row[6]), 1),
                    round(float(row[7]), 1),
                    round(float(row[8]))
                ]
                writer.writerow(formatted_row)
    except Exception as e:
        print(f"Gagal menulis laporan: {e}")

def catat_log(nama_file, pesan):
    """Menambahkan satu baris log tanpa menimpa isi lama (mode 'a')."""
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(nama_file, 'a', encoding='utf-8') as f:
            f.write(f"[{waktu}] {pesan}\n")
    except Exception as e:
        print(f"Gagal mencatat log: {e}")


# ==========================================
# TAHAP D: Class Komoditas (Base Class)
# ==========================================

class Komoditas:
    BATAS_KA = 14.0
    ENERGI = 3.0
    JENIS = "komoditas"

    def __init__(self, batch_id, varietas, bobot, ka):
        self.batch_id = batch_id
        self.varietas = varietas
        self.bobot = float(bobot)
        self.ka = float(ka)

    def kritis_ka(self):
        return self.BATAS_KA + 2.0

    def kristis_ka(self):
        return self.kritis_ka()

    def massa_air(self):
        return self.bobot * (self.ka / 100.0)

    def perlu_dikeringkan(self):
        return self.ka > self.BATAS_KA

    def kategori(self):
        if self.ka <= self.BATAS_KA:
            return "Baik"
        elif self.ka <= self.kritis_ka():
            return "Perlu dikeringkan"
        else:
            return "Kritis"

    def biaya(self, air_uap):
        return air_uap * self.ENERGI * 350.0

    def keringkan(self):
        if not self.perlu_dikeringkan():
            return 0.0
        bobot_awal = self.bobot
        massa_kering = bobot_awal * (1.0 - self.ka / 100.0)
        bobot_akhir = massa_kering / (1.0 - self.BATAS_KA / 100.0)
        air_diuapkan = bobot_awal - bobot_akhir
        self.bobot = bobot_akhir
        self.ka = self.BATAS_KA
        return air_diuapkan

    def saran(self):
        return "Keringkan"

    def __str__(self):
        return f"{self.batch_id} {self.JENIS} {self.varietas} {self.bobot:.1f} kg KA {self.ka:.1f}%"


# ==========================================
# TAHAP E: Class Turunan (Gabah, Jagung, Kedelai)
# ==========================================

class Gabah(Komoditas):
    BATAS_KA = 14.0
    ENERGI = 3.0
    JENIS = "gabah"

    def saran(self):
        return "Jemur"

class Jagung(Komoditas):
    BATAS_KA = 15.0
    ENERGI = 3.2
    JENIS = "jagung"

    def saran(self):
        return "Pipil lalu keringkan"

class Kedelai(Komoditas):
    BATAS_KA = 13.0
    ENERGI = 3.5
    JENIS = "kedelai"

    def __init__(self, batch_id, varietas, bobot, ka):
        super().__init__(batch_id, varietas, bobot, ka)
        self.rentan_retak = True

    def saran(self):
        return "Keringkan perlahan"

def buat_objek(d):
    """Membuat object Komoditas yang sesuai berdasarkan jenisnya."""
    peta_kelas = {
        'gabah': Gabah,
        'jagung': Jagung,
        'kedelai': Kedelai
    }
    jenis = d['jenis'].lower()
    kelas = peta_kelas.get(jenis, Komoditas)
    return kelas(d['batch_id'], d['varietas'], d['bobot'], d['ka'])


# ==========================================
# TAHAP F & G: Class Gudang dan Fungsi Utama
# ==========================================

class Gudang:
    def __init__(self, kapasitas=6000.0):
        self.kapasitas = float(kapasitas)
        self.daftar = []

    def total_bobot(self):
        return sum(obj.bobot for obj in self.daftar)

    def terima(self, batch_obj):
        if self.total_bobot() + batch_obj.bobot <= self.kapasitas:
            self.daftar.append(batch_obj)
            return True
        return False

    def bobot_per_jenis(self):
        hasil = {}
        for obj in self.daftar:
            j = obj.JENIS
            hasil[j] = hasil.get(j, 0.0) + obj.bobot
        return hasil

    def daftar_kritis(self):
        return [obj for obj in self.daftar if obj.kategori() == "Kritis"]


def main():
    catat_log("log_gudang.txt", "Program gudang_komoditas.py dijalankan.")

    # 1. Baca data suhu dan batch
    suhu_list = baca_suhu("suhu.txt")
    data_batch = baca_batch("komoditas.csv")

    if not suhu_list or not data_batch:
        print("Data suhu atau batch kosong/tidak ditemukan.")
        return

    # Analisis suhu
    s_min, s_max, s_avg = ringkasan_suhu(suhu_list)
    suhu_harian = suhu_per_hari(suhu_list, 6)
    suhu_over = suhu_melebihi(suhu_list, 30.0)

    # 2. Proses Gudang
    gudang = Gudang(6000.0)
    ditolak = []
    baris_laporan = []
    
    print("=== PROSES PENERIMAAN BATCH DI GUDANG ===")
    for d in data_batch:
        obj = buat_objek(d)
        ka_awal_asli = obj.ka
        bobot_awal_asli = obj.bobot

        if gudang.terima(obj):
            kategori_awal = obj.kategori()
            air_uap = obj.keringkan()
            biaya_energi = obj.biaya(air_uap)
            bobot_akhir = obj.bobot
            
            baris_laporan.append([
                obj.batch_id, obj.JENIS, obj.varietas,
                bobot_awal_asli, ka_awal_asli,
                kategori_awal,
                bobot_akhir, air_uap, biaya_energi
            ])
        else:
            ditolak.append(obj.batch_id)
            catat_log("log_gudang.txt", f"Batch {obj.batch_id} ditolak karena melebihi kapasitas gudang.")

    # 3. Tulis Laporan CSV
    tulis_laporan("laporan_mutu.csv", baris_laporan)

    # 4. Ringkasan & Output
    ringkasan_teks = []
    ringkasan_teks.append("=== RINGKASAN KOPERASI TANI MAKMUR ===")
    ringkasan_teks.append(f"Total Batch Diterima: {len(gudang.daftar)}")
    ringkasan_teks.append(f"Batch Ditolak (Kapasitas): {ditolak if ditolak else 'Tidak ada'}")
    ringkasan_teks.append(f"Total Bobot Gudang Akhir: {gudang.total_bobot():.1f} kg")
    
    ringkasan_teks.append("\n-- Bobot Per Jenis Setelah Pengeringan --")
    for j, b in gudang.bobot_per_jenis().items():
        ringkasan_teks.append(f"- {j}: {b:.1f} kg")

    total_air_all = sum(row[7] for row in baris_laporan)
    total_biaya_all = sum(row[8] for row in baris_laporan)
    ringkasan_teks.append(f"\nTotal Air Diuapkan: {total_air_all:.1f} kg")
    ringkasan_teks.append(f"Total Biaya Energi: Rp {total_biaya_all:,.0f}")

    ringkasan_teks.append(f"\n-- Analisis Suhu Gudang --")
    ringkasan_teks.append(f"Suhu Min: {s_min}°C, Max: {s_max}°C, Rata-rata: {s_avg:.2f}°C")
    ringkasan_teks.append(f"Jumlah pembacaan melebihi 30.0°C: {len(suhu_over)}")
    
    for idx, hari in enumerate(suhu_harian, 1):
        pelanggaran_hari = sum(1 for s in hari if s > 30.0)
        ringkasan_teks.append(f"Hari ke-{idx}: {len(hari)} pembacaan, Pelanggaran >30°C: {pelanggaran_hari}")

    ringkasan_teks.append(f"\n-- Tiga Batch Pertama Beserta Saran --")
    for obj in gudang.daftar[:3]:
        ringkasan_teks.append(f"• {obj} | Saran: {obj.saran()}")

    teks_gabungan = "\n".join(ringkasan_teks)
    print(teks_gabungan)

    # Simpan ke ringkasan.txt
    try:
        with open("ringkasan.txt", "w", encoding="utf-8") as f:
            f.write(teks_gabungan)
        print("\nBerhasil menghasilkan berkas: laporan_mutu.csv, ringkasan.txt, dan log_gudang.txt")
    except Exception as e:
        print(f"Gagal menyimpan ringkasan.txt: {e}")

if __name__ == "__main__":
    main()