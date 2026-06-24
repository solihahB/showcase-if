# Implementation Plan: Penambahan Manajemen Pengguna di Admin Panel

## Goal Description
Menambahkan menu "Manajemen Pengguna" pada halaman Panel Administrasi (`admin/index.vue`). Menu ini memungkinkan Admin untuk mendaftarkan data pengguna baru secara manual (Dosen, Mahasiswa, Tendik, maupun Admin lainnya).

## User Review Required
> [!IMPORTANT]
> Saat ini *endpoint* pendaftaran pengguna (`POST /auth/register`) memiliki validasi ketat terkait *domain* email di *backend*:
> - **Mahasiswa**: Wajib berakhiran `@mhs.kampus.ac.id`
> - **Dosen/Tendik/Admin**: Wajib berakhiran `@kampus.ac.id`
>
> Form Manajemen Pengguna yang baru ini akan memanggil *backend* tersebut. Artinya, jika Anda memasukkan email sembarangan (misal: `test@gmail.com`), sistem akan menolaknya. 
> 
> **Pertanyaan:** Apakah aturan validasi *domain* email ini masih dipertahankan, atau Anda ingin agar khusus untuk pendaftaran oleh Admin, aturan validasi *domain* email ini diabaikan?

## Proposed Changes

### Frontend

#### 1. `frontend/app/pages/admin/index.vue`
- Menambahkan tab baru berjudul **"👥 Manajemen Pengguna"**.
- Membuat formulir pendaftaran pengguna dengan isian:
  - Nama Depan & Nama Belakang
  - Email (Sesuai role)
  - Password
  - Peran (Role: Mahasiswa, Dosen, Tendik, Admin)
  - NIM / NIP
- Menghubungkan form tersebut ke API *endpoint* `/auth/register`.
- Menampilkan pesan sukses / *error* sesuai respons *server*.
- Merefresh daftar *dropdown* pengguna pada Data Entry Sentral setelah pengguna baru berhasil ditambahkan.

### Backend
*(Tidak ada perubahan backend yang diperlukan jika validasi domain tetap dipertahankan, karena endpoint registrasi sudah tersedia dan mendukung pembuatan semua role)*

## Verification Plan
1. Admin membuka halaman `/admin`.
2. Admin membuka tab "Manajemen Pengguna".
3. Admin mencoba menambahkan Dosen baru dengan email `dosen@kampus.ac.id`.
4. Admin mencoba menambahkan Mahasiswa dengan email `mahasiswa@mhs.kampus.ac.id`.
5. Memastikan akun berhasil dibuat dan nama mereka langsung muncul di *dropdown* form "Data Entry Sentral" sebagai target karya.
