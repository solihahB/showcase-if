# Buku Panduan Pengguna & Deploy: Showcase IF

Dokumen ini berisi panduan teknis untuk melakukan *deployment* (rilis) aplikasi **Showcase IF** ke server produksi, serta manual penggunaan fungsionalitas aplikasi sehari-hari untuk sivitas akademika dan administrator.

---

## Bagian 1: Panduan Deployment Server

Aplikasi ini menggunakan arsitektur modern yang terdiri dari:
- **Backend:** Python / Django (REST Framework)
- **Frontend:** Node.js / Nuxt 4 (Vue 3)
- **Database:** PostgreSQL (Disarankan untuk produksi) / SQLite (Bawaan)

### Prasyarat Sistem
Sebelum melakukan deploy, pastikan server (VPS/Cloud) Anda memiliki:
- Python 3.10+
- Node.js 18+ (Disarankan versi LTS terbaru)
- Nginx (sebagai Reverse Proxy)
- PM2 (opsional, untuk manajemen *process* Node.js)
- Database server (contoh: PostgreSQL)

### Langkah 1: Deploy Backend (Django)

1. **Persiapkan Direktori dan Virtual Environment**
   ```bash
   cd /path/to/server/showcase_if/backend
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install Dependensi**
   ```bash
   pip install -r requirements.txt
   pip install gunicorn # Tambahan untuk server produksi
   ```

3. **Konfigurasi Environment Variable**
   Buat file `.env` di folder `backend/core/` (atau root backend) dan atur variabel keamanan:
   ```env
   DEBUG=False
   SECRET_KEY=ganti_dengan_kunci_rahasia_anda_yang_sangat_panjang
   ALLOWED_HOSTS=api.domain-anda.com,127.0.0.1
   CORS_ALLOWED_ORIGINS=https://domain-anda.com
   ```

4. **Migrasi Database dan Collect Static**
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```

5. **Jalankan dengan Gunicorn/Uvicorn**
   Jalankan backend sebagai daemon menggunakan `systemd` atau `supervisor`. Contoh command jalannya:
   ```bash
   gunicorn core.wsgi:application --bind 127.0.0.1:8000 --workers 3
   ```

### Langkah 2: Deploy Frontend (Nuxt 4)

1. **Install Dependensi**
   ```bash
   cd /path/to/server/showcase_if/frontend
   npm install
   ```

2. **Sesuaikan URL API**
   Buka `app/composables/useApi.ts` atau `.env` Nuxt Anda. Pastikan baseURL mengarah ke domain backend produksi Anda:
   ```typescript
   // Ubah baseURL di konfigurasi production
   baseURL: 'https://api.domain-anda.com/api',
   ```

3. **Build Aplikasi Production**
   ```bash
   npm run build
   ```
   *Proses ini akan mengenerate folder `.output`.*

4. **Jalankan Server Node (dengan PM2)**
   Nuxt mengenerate server Node mandiri untuk *Server-Side Rendering* (SSR).
   ```bash
   npm install -g pm2
   pm2 start .output/server/index.mjs --name "showcase-frontend"
   pm2 save
   ```
   *Frontend sekarang berjalan di `http://127.0.0.1:3000`.*

### Langkah 3: Konfigurasi Nginx (Reverse Proxy)

Anda perlu Nginx untuk menerima *traffic* web dari port 80/443 (HTTP/HTTPS) dan meneruskannya ke backend/frontend.

**Blok Frontend (domain-anda.com):**
```nginx
server {
    listen 80;
    server_name domain-anda.com;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

**Blok Backend API (api.domain-anda.com):**
```nginx
server {
    listen 80;
    server_name api.domain-anda.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /media/ {
        alias /path/to/server/showcase_if/backend/media/;
    }

    location /static/ {
        alias /path/to/server/showcase_if/backend/staticfiles/;
    }
}
```

Restart Nginx: `sudo systemctl restart nginx`

---

## Bagian 2: Manual Penggunaan Aplikasi

### 1. Registrasi & Login (Sivitas Akademika)
Semua pengguna (Mahasiswa, Dosen, Tendik) dapat membuat akun melalui halaman **Daftar Akun**:
- Klik tombol **Masuk** di pojok kanan atas beranda.
- Pindah ke tab **Daftar Akun**.
- Isi form (pilih peran: Mahasiswa, Dosen, atau Tendik), gunakan Email Kampus.
- Setelah berhasil, kembali ke tab **Masuk** dan login menggunakan email dan password.

### 2. Mengunggah Karya / Proyek Teknologi
1. Login ke aplikasi, lalu klik nama Anda di sudut kanan atas dan pilih **Dashboard**.
2. Di halaman Dashboard Kontributor, pilih tab **➕ Unggah Karya**.
3. Isi formulir dengan lengkap:
   - **Judul** dan **Kategori** karya.
   - **Deskripsi** proyek dan **Dosen Pembimbing**.
   - Tautan **Live Demo** atau **Repositori GitHub**.
   - **Wajib:** Unggah *Thumbnail* (gambar representasi 16:9). File media demo tambahan (*video*) bersifat opsional.
4. Klik **Ajukan Karya Sekarang**.
> [!NOTE]
> Karya yang baru diajukan statusnya adalah "Menunggu Review" dan tidak akan langsung tampil di publik hingga disetujui oleh Admin.

### 3. Mengunggah Pencapaian / Prestasi
1. Pada halaman **Dashboard**, pilih tab **➕ Unggah Prestasi**.
2. Masukkan judul kompetisi/penghargaan, tahun, dan tingkatan (Lokal/Nasional/Internasional).
3. Berikan deskripsi detail mengenai juara dan jumlah peserta lomba.
4. Unggah foto atau PDF *Sertifikat*.
5. Klik **Simpan Data Prestasi**. (Pencapaian prestasi juga membutuhkan moderasi Admin sebelum terpublikasi).

### 4. Jelajah dan Interaksi Karya (Pengunjung & Member)
- **Menu Jelajah Karya:** Fitur ini dapat diakses publik. Pengunjung bisa memfilter karya berdasarkan peran (Mahasiswa/Dosen), Kategori Teknologi, atau melakukan pencarian teks.
- **Interaksi:** Jika Anda sudah Login, Anda dapat memberikan **Rating Bintang (1-5)** pada setiap karya.
- **Komentar:** Pengunjung *Guest* (tanpa login) bisa berkomentar dengan mengisi form "Nama Pengunjung". Pengguna ter-login otomatis menggunakan nama asli pada komentar mereka.

### 5. Panel Administrasi (Khusus Admin/Kaprodi)
Jika akun Anda telah diset statusnya sebagai **Admin** di level database backend (atau superuser), Anda akan melihat tombol **🛡️ Halaman Panel Admin** di Sidebar Dashboard Anda.
- **Tab Antrean Moderasi:** Admin melihat seluruh karya. Admin bisa menekan tombol **Setujui (Publish)** untuk mempublikasi karya ke etalase publik, atau **Tolak (Reject)**.
- **Tab Data Entry Sentral:** Apabila mahasiswa atau alumni tidak bisa mengunggah sendiri, Admin bisa memilih dari *Dropdown User*, dan mengunggah Karya / Prestasi mewakili pengguna tersebut secara paksa tanpa harus login sebagai mereka.
