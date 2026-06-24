# Manual User Testing (Black Box) - Showcase IF

Dokumen ini berisi panduan pengujian fungsionalitas aplikasi menggunakan metode *Black Box Testing*. Pengujian dilakukan pada *environment* lokal dengan database bawaan (SQLite).

## 1. Konfigurasi Lingkungan Pengujian (Testing Environment)

Sistem saat ini dikonfigurasi untuk menggunakan **SQLite** secara bawaan pada file konfigurasi Django `core/settings.py`. Database ini menyimpan seluruh data pengujian, dan *cache* dijalankan dengan opsi cadangan atau Redis lokal.

### Akun Pengujian yang Tersedia
Saya telah membuatkan akun uji coba untuk masing-masing peran (role). Anda dapat menggunakan akun ini selama proses testing:

| Peran (Role) | Email Login | Password | Keterangan |
| :--- | :--- | :--- | :--- |
| **Mahasiswa** | `mahasiswa@mhs.kampus.ac.id` | `password123` | Role default, bisa unggah karya & prestasi mahasiswa. |
| **Dosen** | `dosen@kampus.ac.id` | `password123` | Bisa unggah karya (mis. publikasi riset) & prestasi dosen. |
| **Tendik** | `tendik@kampus.ac.id` | `password123` | Bisa unggah inovasi sistem / modul panduan lab. |
| **Admin** | `admin@kampus.ac.id` | `adminpassword` | Memiliki akses ke Panel Admin untuk moderasi. |

---

## 2. Skenario Pengujian (Test Cases)

Silakan ikuti langkah-langkah di bawah ini untuk memvalidasi fitur-fitur aplikasi.

### Skenario 1: Autentikasi & Registrasi (Semua Pengguna)
**Tujuan:** Memastikan fitur daftar dan login berjalan baik.

1. **Test Registrasi Gagal (Validasi Input):**
   - Buka halaman **Login** dan pindah ke tab **Daftar Akun**.
   - Biarkan email atau password kosong, klik **Daftarkan Akun**.
   - *Expected Output:* Muncul pesan error (*Harap isi seluruh field bertanda bintang*).
2. **Test Registrasi Berhasil:**
   - Isi formulir registrasi lengkap dengan email baru (contoh: `baru@mhs.kampus.ac.id`), password, dan peran `Mahasiswa`.
   - Klik **Daftarkan Akun**.
   - *Expected Output:* Pesan sukses muncul dan form dikembalikan ke tab Login.
3. **Test Login Berhasil:**
   - Gunakan email `mahasiswa@mhs.kampus.ac.id` dan password `password123`.
   - *Expected Output:* Berhasil masuk dan dialihkan ke halaman **Dashboard**. Nama pengguna muncul di pojok kanan atas (*navbar*).

---

### Skenario 2: Fitur Mahasiswa, Dosen & Tendik (Kontributor)
**Tujuan:** Memastikan user dapat mengunggah portofolio mereka sendiri.

1. **Akses Dashboard:**
   - Login menggunakan akun `dosen@kampus.ac.id`.
   - Masuk ke menu **Dashboard**.
   - *Expected Output:* Terlihat profil Dosen, dan tab navigasi "Karya Saya", "Unggah Karya", "Unggah Prestasi".
2. **Unggah Karya Baru:**
   - Pilih tab **➕ Unggah Karya**.
   - Isi judul karya, kategori (jika kosong, biarkan error muncul untuk tes validasi), deskripsi, dan unggah gambar thumbnail.
   - Klik **Ajukan Karya Sekarang**.
   - *Expected Output:* Muncul notifikasi sukses. Form di-*reset*, dan layar kembali ke tab "Karya Saya".
3. **Validasi Status Karya:**
   - Di tab "Karya Saya", cek karya yang baru diunggah.
   - *Expected Output:* Status karya tersebut harus **"Menunggu Review"** (warna kuning/amber), bukan "Aktif".
4. **Unggah Prestasi:**
   - Beralih ke tab **➕ Unggah Prestasi**.
   - Isi data juara lomba, tingkat (Nasional), tahun, dan deskripsi.
   - Klik **Simpan Data Prestasi**.
   - *Expected Output:* Pesan sukses muncul.

> [!IMPORTANT]  
> Anda dapat mengulangi langkah di atas dengan menggunakan akun Mahasiswa atau Tendik. Logika aplikasinya sama, hanya data yang dikelompokkan berdasarkan Role masing-masing user.

---

### Skenario 3: Fitur Administrator (Panel Admin & Moderasi)
**Tujuan:** Memastikan admin dapat menyaring (*filter*) konten sampah dan melakukan *Data Entry* mewakili orang lain.

1. **Akses Panel Admin:**
   - Login menggunakan akun `admin@kampus.ac.id`.
   - Di Dashboard, klik tombol besar berwarna ungu: **🛡️ Halaman Panel Admin**.
   - *Expected Output:* Muncul halaman panel administrasi dengan tab "Antrean Moderasi" dan "Data Entry Sentral".
2. **Moderasi Karya (Approve/Reject):**
   - Di tab **Antrean Moderasi**, cari karya yang tadi Anda unggah dengan status "Menunggu Review".
   - Klik tombol hijau **Setujui (Publish)**.
   - *Expected Output:* Status karya berubah menjadi "PUBLISHED" (warna hijau). 
   - (Uji coba juga tombol merah **Tolak** untuk melihat perubahannya).
3. **Data Entry Sentral (Proxy Upload):**
   - Beralih ke tab **✍️ Data Entry Sentral**.
   - Pada dropdown "Pilih Sivitas Akademika Sasaran", pilih nama dosen atau mahasiswa tertentu (contoh: Mahasiswa Test).
   - Isi form Karya (Judul, deskripsi, thumbnail).
   - Klik **Simpan Karya Mewakili Pengguna**.
   - *Expected Output:* Data karya berhasil dibuat, dan karya tersebut akan menjadi milik user yang Anda pilih di dropdown.

---

### Skenario 4: Fitur Pengunjung (Publik / Guest)
**Tujuan:** Memastikan fitur interaksi sosial berjalan dengan baik.

1. **Lihat Etalase (Explore):**
   - Jangan login (Logout jika sedang login).
   - Buka halaman Beranda, klik **Mulai Menjelajah** (masuk ke halaman Jelajah).
   - Cari karya yang tadi telah di-*Publish* oleh Admin.
   - *Expected Output:* Karya tersebut harus muncul di daftar pencarian, sedangkan karya dengan status "Menunggu Review" atau "Ditolak" **TIDAK BOLEH** muncul.
2. **Berikan Komentar sebagai Guest:**
   - Klik "Lihat Detail Proyek" pada salah satu karya.
   - Scroll ke bagian bawah halaman detail.
   - Karena Anda tidak login, isikan "Nama Pengunjung" dan tulis pesan komentar.
   - Klik **Kirim Komentar**.
   - *Expected Output:* Komentar muncul secara *real-time* tanpa memuat ulang (*refresh*) paksa seluruh browser.
3. **Berikan Rating (Pengecekan Otorisasi - jika diimplementasi):**
   - Coba klik tombol Bintang (Rating) sebagai Guest.
   - *Expected Output:* Biasanya sistem akan menolak (error) atau memunculkan pesan "Silakan login untuk memberikan rating". Jika Anda login sebagai Mahasiswa, sistem akan menerima nilai bintang dan menghitung ulang rata-ratanya.

---

## Kesimpulan
Lakukan pengujian secara bertahap mulai dari Skenario 1 hingga 4. Gunakan fitur *DevTools* Nirkabel (F12 di *browser*) tab `Network` jika ingin memantau balasan dari API backend secara langsung selama proses Black Box Testing. Jika ditemukan error atau lambatnya *loading*, Anda bisa melihat logs pada *terminal/console* server Anda.
