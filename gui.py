import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_BASE = "http://127.0.0.1:8000"

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Login - Aplikasi Mahasiswa")
        self.root.geometry("400x300")
        self.token = None

        frame = tk.Frame(root, padx=20, pady=20)
        frame.pack(expand=True)

        tk.Label(frame, text="Email:").grid(row=0, column=0, sticky="w", pady=5)
        self.email_entry = tk.Entry(frame, width=30)
        self.email_entry.grid(row=0, column=1, pady=5)

        tk.Label(frame, text="Password:").grid(row=1, column=0, sticky="w", pady=5)
        self.password_entry = tk.Entry(frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, pady=5)

        self.login_btn = tk.Button(frame, text="Login", command=self.login)
        self.login_btn.grid(row=2, column=0, columnspan=2, pady=20)

    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not email or not password:
            messagebox.showwarning("Input tidak lengkap", "Harap isi email dan password!")
            return
        try:
            resp = requests.post(f"{API_BASE}/login", json={"email": email, "password": password})
            if resp.status_code == 200:
                data = resp.json()
                self.token = data["access_token"]
                messagebox.showinfo("Sukses", "Login berhasil!")
                self.root.destroy()
                self.open_main_app()
            else:
                error = resp.json().get("detail", "Login gagal")
                messagebox.showerror("Login Gagal", error)
        except Exception as e:
            messagebox.showerror("Error", f"Tidak dapat terhubung ke server: {e}")

    def open_main_app(self):
        root_main = tk.Tk()
        MahasiswaApp(root_main, self.token)
        root_main.mainloop()

class MahasiswaApp:
    def __init__(self, root, token):
        self.root = root
        self.token = token
        self.root.title("Data Mahasiswa - Dengan JWT")
        self.root.geometry("750x500")
        self.current_id = None

        info_frame = tk.Frame(root)
        info_frame.pack(fill="x", padx=10, pady=5)
        tk.Label(info_frame, text="Berhasil login! Token tersimpan.").pack(side="left")
        tk.Button(info_frame, text="Logout", command=self.logout).pack(side="right")

        form_frame = tk.LabelFrame(root, text="Form Mahasiswa", padx=10, pady=10)
        form_frame.pack(padx=10, pady=10, fill="x")

        tk.Label(form_frame, text="Nama:").grid(row=0, column=0, sticky="w")
        self.nama_entry = tk.Entry(form_frame, width=30)
        self.nama_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="NIM:").grid(row=1, column=0, sticky="w")
        self.nim_entry = tk.Entry(form_frame, width=30)
        self.nim_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Jurusan:").grid(row=2, column=0, sticky="w")
        self.jurusan_entry = tk.Entry(form_frame, width=30)
        self.jurusan_entry.grid(row=2, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        self.btn_add = tk.Button(btn_frame, text="Tambah", command=self.add_mahasiswa, bg="green", fg="white")
        self.btn_add.pack(side="left", padx=5)
        self.btn_update = tk.Button(btn_frame, text="Update", command=self.update_mahasiswa, bg="orange", state="disabled")
        self.btn_update.pack(side="left", padx=5)
        self.btn_delete = tk.Button(btn_frame, text="Hapus", command=self.delete_mahasiswa, bg="red", fg="white", state="disabled")
        self.btn_delete.pack(side="left", padx=5)
        self.btn_clear = tk.Button(btn_frame, text="Clear Form", command=self.clear_form)
        self.btn_clear.pack(side="left", padx=5)

        tree_frame = tk.LabelFrame(root, text="Daftar Mahasiswa")
        tree_frame.pack(padx=10, pady=10, fill="both", expand=True)

        columns = ("id", "nama", "nim", "jurusan")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        self.tree.heading("id", text="ID")
        self.tree.heading("nama", text="Nama")
        self.tree.heading("nim", text="NIM")
        self.tree.heading("jurusan", text="Jurusan")
        self.tree.column("id", width=40)
        self.tree.column("nama", width=200)
        self.tree.column("nim", width=120)
        self.tree.column("jurusan", width=150)
        self.tree.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.refresh_data()

    def clear_form(self):
        self.nama_entry.delete(0, tk.END)
        self.nim_entry.delete(0, tk.END)
        self.jurusan_entry.delete(0, tk.END)
        self.current_id = None
        self.btn_update.config(state="disabled")
        self.btn_delete.config(state="disabled")
        self.btn_add.config(state="normal")

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        values = item["values"]
        if values:
            self.current_id = values[0]
            self.nama_entry.delete(0, tk.END)
            self.nama_entry.insert(0, values[1])
            self.nim_entry.delete(0, tk.END)
            self.nim_entry.insert(0, values[2])
            self.jurusan_entry.delete(0, tk.END)
            self.jurusan_entry.insert(0, values[3])
            self.btn_update.config(state="normal")
            self.btn_delete.config(state="normal")
            self.btn_add.config(state="disabled")

    def _get_headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    def refresh_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            resp = requests.get(f"{API_BASE}/mahasiswa", headers=self._get_headers())
            if resp.status_code == 200:
                data = resp.json()
                for mhs in data:
                    self.tree.insert("", "end", values=(mhs["id"], mhs["nama"], mhs["nim"], mhs["jurusan"]))
            else:
                messagebox.showerror("Error", f"Gagal mengambil data: {resp.text}")
        except Exception as e:
            messagebox.showerror("Koneksi Error", f"Tidak dapat terhubung ke server API.\nError: {e}")

    def add_mahasiswa(self):
        nama = self.nama_entry.get().strip()
        nim = self.nim_entry.get().strip()
        jurusan = self.jurusan_entry.get().strip()
        if not nama or not nim or not jurusan:
            messagebox.showwarning("Input tidak lengkap", "Semua field harus diisi!")
            return
        payload = {"nama": nama, "nim": nim, "jurusan": jurusan}
        try:
            resp = requests.post(f"{API_BASE}/mahasiswa", json=payload, headers=self._get_headers())
            if resp.status_code == 200:
                messagebox.showinfo("Sukses", "Data berhasil ditambahkan")
                self.clear_form()
                self.refresh_data()
            else:
                messagebox.showerror("Gagal", f"Error: {resp.text}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def update_mahasiswa(self):
        if self.current_id is None:
            messagebox.showwarning("Pilih data", "Silakan pilih data yang akan diupdate")
            return
        nama = self.nama_entry.get().strip()
        nim = self.nim_entry.get().strip()
        jurusan = self.jurusan_entry.get().strip()
        if not nama or not nim or not jurusan:
            messagebox.showwarning("Input tidak lengkap", "Semua field harus diisi!")
            return
        payload = {"nama": nama, "nim": nim, "jurusan": jurusan}
        try:
            resp = requests.put(f"{API_BASE}/mahasiswa/{self.current_id}", json=payload, headers=self._get_headers())
            if resp.status_code == 200:
                messagebox.showinfo("Sukses", "Data berhasil diupdate")
                self.clear_form()
                self.refresh_data()
            else:
                messagebox.showerror("Gagal", f"Error: {resp.text}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_mahasiswa(self):
        if self.current_id is None:
            messagebox.showwarning("Pilih data", "Silakan pilih data yang akan dihapus")
            return
        confirm = messagebox.askyesno("Konfirmasi", f"Hapus mahasiswa dengan ID {self.current_id}?")
        if confirm:
            try:
                resp = requests.delete(f"{API_BASE}/mahasiswa/{self.current_id}", headers=self._get_headers())
                if resp.status_code == 200:
                    messagebox.showinfo("Sukses", "Data berhasil dihapus")
                    self.clear_form()
                    self.refresh_data()
                else:
                    messagebox.showerror("Gagal", f"Error: {resp.text}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def logout(self):
        self.root.destroy()
        new_root = tk.Tk()
        LoginApp(new_root)
        new_root.mainloop()

if __name__ == "__main__":
    root = tk.Tk()
    login_app = LoginApp(root)
    root.mainloop()