========================================
APLIKASI DATA MAHASISWA - REST API + JWT
========================================

Cara Menjalankan:

1. Install Python 3.8+
2. Buka terminal di folder ini, buat virtual environment (opsional):
     python -m venv venv
     venv\Scripts\activate    (Windows)
3. Install library:
     pip install -r requirements.txt
4. Buat file .env (sudah disertakan) – isi dengan data Supabase Anda sendiri:
     SUPABASE_URL=https://rzqvliyxykbqbxkgldskl.supabase.co
     SUPABASE_KEY=sb_publishable_V1w0o8xPV6rpV_1lnJtckA_Ij4VraDN
     TABLE=mahasiswa
5. Buat tabel 'mahasiswa' di SQL Editor Supabase:
     CREATE TABLE mahasiswa (
         id SERIAL PRIMARY KEY,
         nama TEXT NOT NULL,
         nim TEXT UNIQUE NOT NULL,
         jurusan TEXT NOT NULL
     );
6. Buat user untuk login di Authentication -> Users -> Add User (email dan password).
   Matikan "Confirm email" di Authentication -> Providers -> Email (toggle OFF).
7. Jalankan server FastAPI:
     uvicorn main:app --reload --port 8000
8. Buka terminal baru, jalankan GUI:
     python gui.py
9. Login dengan user yang sudah dibuat, lalu lakukan CRUD.

Catatan:
- Aplikasi menggunakan JWT authentication via Supabase Auth.
- Pastikan koneksi internet stabil dan dapat mengakses supabase.co.