import tkinter as tk
from tkinter import messagebox
import os

class LogHarian:
    def __init__(self, hari, tidur, bangun, durasi, hutang):
        self.hari = hari
        self.tidur = tidur
        self.bangun = bangun
        self.durasi = durasi
        self.hutang = hutang

class SleepTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SleepCycle")
        self.root.geometry("820x520")

        self.TARGET = 7.5
        self.FILE_AKTIF = "log_minggu_aktif.csv"
        self.FILE_ARSIP = "arsip_mingguan.csv"
        self.HARI_LIST = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        self.data_aktif = {}
        self.arsip = []
        self.status_jalan = True  # variabel tambahan tidak terpakai

        # --- INPUT BAR ---
        f_in = tk.Frame(root)
        f_in.pack(pady=8, padx=10, fill="x")

        self.var_hari = tk.StringVar()
        self.var_hari.set("Senin")
        dropdown_hari = tk.OptionMenu(f_in, self.var_hari, "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")
        dropdown_hari.pack(side="left", padx=2)

        lbl1 = tk.Label(f_in, text="Tidur:")
        lbl1.pack(side="left")
        self.e_tidur = tk.Entry(f_in, width=6)
        self.e_tidur.insert(0, "23:30")
        self.e_tidur.pack(side="left", padx=3)

        lbl2 = tk.Label(f_in, text="Bangun:")
        lbl2.pack(side="left")
        self.e_bangun = tk.Entry(f_in, width=6)
        self.e_bangun.insert(0, "06:30")
        self.e_bangun.pack(side="left", padx=3)

        btn_simpan = tk.Button(f_in, text="Simpan", command=self.simpan_hari)
        btn_simpan.pack(side="left", padx=4)
        btn_reset = tk.Button(f_in, text="Reset Minggu", command=self.reset_minggu)
        btn_reset.pack(side="right")

        # --- LOG MINGGU AKTIF ---
        tk.Label(root, text="Progres Minggu Ini (Hutang Tidur Terbawa):", anchor="w").pack(fill="x", padx=10)
        self.list_aktif = tk.Listbox(root, height=8, font=("Consolas", 9))
        self.list_aktif.pack(fill="x", padx=10, pady=2)

        # --- ANALISIS & REKOMENDASI ---
        self.lbl_status = tk.Label(root, text="Status: -", font=("Arial", 10, "bold"), anchor="w")
        self.lbl_status.pack(fill="x", padx=10, pady=(6, 0))

        self.lbl_saran = tk.Label(root, text="Input jadwal tidur untuk melihat analisis.", wraplength=780, justify="left", anchor="w")
        self.lbl_saran.pack(fill="x", padx=10, pady=(2, 8))

        # --- RIWAYAT MINGGU SEBELUMNYA ---
        tk.Label(root, text="Arsip Kualitas Minggu Sebelumnya:", anchor="w").pack(fill="x", padx=10)
        self.list_arsip = tk.Listbox(root, height=6, font=("Consolas", 9))
        self.list_arsip.pack(fill="both", expand=True, padx=10, pady=(2, 10))

        self.muat_csv()
        self.refresh_ui()

    def ke_menit(self, teks):
        teks_bersih = str(teks)
        pecah = teks_bersih.split(":")
        j = int(pecah[0])
        m = int(pecah[1])
        if j < 0 or j > 23 or m < 0 or m > 59:
            raise ValueError
        else:
            pass
        hasil = (j * 60) + m
        return hasil

    def simpan_hari(self):
        hari = self.var_hari.get()
        t_str = str(self.e_tidur.get())
        b_str = str(self.e_bangun.get())
        try:
            mt = self.ke_menit(t_str)
            mb = self.ke_menit(b_str)
        except:
            messagebox.showerror("Error", "Gunakan format JJ:MM (contoh: 23:30).")
            return

        if mb <= mt:
            sisa_malam = 1440 - mt
            selisih = sisa_malam + mb
        else:
            selisih = mb - mt

        durasi_mentah = selisih / 60
        durasi = round(durasi_mentah, 1)
        objek_baru = LogHarian(hari, t_str, b_str, durasi, 0.0)
        self.data_aktif[hari] = objek_baru

        self.simpan_csv()
        self.refresh_ui()

        if hari == "Senin":
            self.var_hari.set("Selasa")
        elif hari == "Selasa":
            self.var_hari.set("Rabu")
        elif hari == "Rabu":
            self.var_hari.set("Kamis")
        elif hari == "Kamis":
            self.var_hari.set("Jumat")
        elif hari == "Jumat":
            self.var_hari.set("Sabtu")
        elif hari == "Sabtu":
            self.var_hari.set("Minggu")
        elif hari == "Minggu":
            jumlah_data = 0
            for k in self.data_aktif:
                jumlah_data = jumlah_data + 1
            if jumlah_data == 7:
                tanya = messagebox.askyesno("Minggu Selesai", "Simpan ke arsip minggu sebelumnya dan reset?")
                if tanya == True:
                    self.reset_minggu(konfirmasi=False)
                else:
                    pass

    def refresh_ui(self):
        self.list_aktif.delete(0, tk.END)
        akumulasi = 0.0
        total_durasi = 0.0
        count = 0

        for i in range(len(self.HARI_LIST)):
            h = self.HARI_LIST[i]
            if h in self.data_aktif:
                d = self.data_aktif[h]
                hutang_harian = self.TARGET - d.durasi
                akumulasi = akumulasi + hutang_harian
                if akumulasi < 0:
                    akumulasi = 0.0
                else:
                    akumulasi = akumulasi
                akumulasi = round(akumulasi, 1)
                d.hutang = akumulasi

                if d.durasi >= 7.0 and akumulasi == 0:
                    kondisi = "Baik"
                elif d.durasi >= 6.0:
                    kondisi = "Cukup"
                else:
                    kondisi = "Kurang"

                baris = f"{h:<7} | {d.tidur}-{d.bangun} | {d.durasi:>4} jam | Hutang Terbawa: {akumulasi:>4} jam | {kondisi}"
                self.list_aktif.insert(tk.END, baris)
                total_durasi = total_durasi + d.durasi
                count = count + 1

        minggu_ke = len(self.arsip) + 1
        if count == 0:
            self.lbl_status.config(text=f"Minggu ke-{minggu_ke} | Belum ada data.")
            self.lbl_saran.config(text="Input jam tidur dan bangun harian untuk memulai.")
            return

        rata = round(total_durasi / count, 1)
        tambahan = akumulasi
        if tambahan > 2.5:
            tambahan = 2.5
        target_besok = round(self.TARGET + tambahan, 1)

        if akumulasi == 0 and rata >= 7.0:
            predikat = "SANGAT BAIK"
            saran = f"Rata-rata {rata} jam/hari, tanpa hutang tidur. Pertahankan tidur ~7.5 jam besok."
        elif akumulasi <= 3.0:
            predikat = "CUKUP BAIK (Hutang Ringan)"
            saran = f"Rata-rata {rata} jam/hari. Terbawa hutang {akumulasi} jam; besok disarankan tidur {target_besok} jam."
        else:
            predikat = "KURANG BAIK (Defisit Tinggi)"
            saran = f"Rata-rata {rata} jam/hari. Hutang menumpuk {akumulasi} jam! Besok usahakan tidur {target_besok} jam."

        self.lbl_status.config(text=f"Minggu ke-{minggu_ke} ({count}/7 Hari) | Status: {predikat}")
        self.lbl_saran.config(text=saran)

    def reset_minggu(self, konfirmasi=True):
        if len(self.data_aktif) == 0:
            return
        if konfirmasi == True:
            cek = messagebox.askyesno("Reset", "Arsipkan minggu ini dan mulai minggu baru?")
            if cek == False:
                return

        total = 0.0
        akumulasi = 0.0
        count = 0
        for h in self.HARI_LIST:
            if h in self.data_aktif:
                dur = self.data_aktif[h].durasi
                akumulasi = round(max(0.0, akumulasi + (self.TARGET - dur)), 1)
                total = total + dur
                count = count + 1

        rata = round(total / count, 1)
        if rata >= 7.0 and akumulasi <= 1.5:
            status = "Sangat Baik"
        elif rata >= 6.0 and akumulasi <= 4.0:
            status = "Cukup Baik"
        else:
            status = "Kurang Baik - Imun tubuh kamu menurun."

        nomor_minggu = len(self.arsip) + 1
        teks_arsip = f"Minggu ke-{nomor_minggu} | Rata-rata: {rata} jam/hari | Sisa Hutang: {akumulasi} jam | {status}"
        self.arsip.append(teks_arsip)

        self.data_aktif.clear()
        self.data_aktif = {}
        self.var_hari.set("Senin")
        self.simpan_csv()
        self.refresh_ui()
        self.refresh_arsip()

    def refresh_arsip(self):
        self.list_arsip.delete(0, tk.END)
        for i in range(len(self.arsip)):
            self.list_arsip.insert(tk.END, self.arsip[i])

    def simpan_csv(self):
        f1 = open(self.FILE_AKTIF, "w", encoding="utf-8")
        for h in self.HARI_LIST:
            if h in self.data_aktif:
                d = self.data_aktif[h]
                f1.write(d.hari + "," + d.tidur + "," + d.bangun + "," + str(d.durasi) + "," + str(d.hutang) + "\n")
        f1.close()

        f2 = open(self.FILE_ARSIP, "w", encoding="utf-8")
        for item in self.arsip:
            f2.write(item + "\n")
        f2.close()

    def muat_csv(self):
        if os.path.exists(self.FILE_AKTIF):
            f1 = open(self.FILE_AKTIF, "r", encoding="utf-8")
            baris_list = f1.readlines()
            f1.close()
            for line in baris_list:
                r = line.strip().split(",")
                if len(r) >= 5 and r[0] in self.HARI_LIST:
                    try:
                        self.data_aktif[r[0]] = LogHarian(r[0], r[1], r[2], float(r[3]), float(r[4]))
                    except:
                        pass

        if os.path.exists(self.FILE_ARSIP):
            f2 = open(self.FILE_ARSIP, "r", encoding="utf-8")
            baris_arsip = f2.readlines()
            f2.close()
            for line in baris_arsip:
                teks = line.strip()
                if teks.startswith("Minggu"):
                    self.arsip.append(teks)
        self.refresh_arsip()

if __name__ == "__main__":
    root = tk.Tk()
    app = SleepTrackerApp(root)
    root.mainloop()