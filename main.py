import os
import requests
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from dotenv import load_dotenv
from supabase import create_client, Client
from typing import List

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
TABLE = os.getenv("TABLE")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="API Mahasiswa dengan JWT Auth")
security = HTTPBearer()

class LoginRequest(BaseModel):
    email: str
    password: str

class Mahasiswa(BaseModel):
    id: int = None
    nama: str
    nim: str
    jurusan: str

class MahasiswaCreate(BaseModel):
    nama: str
    nim: str
    jurusan: str

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        user = supabase.auth.get_user(token)
        if user.user is None:
            raise HTTPException(status_code=401, detail="Token tidak valid")
        return user.user
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

def supabase_request(method: str, path: str, token: str, json_data=None):
    url = f"{SUPABASE_URL}/rest/v1/{path}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    if method == "GET":
        resp = requests.get(url, headers=headers)
    elif method == "POST":
        resp = requests.post(url, headers=headers, json=json_data)
    elif method == "PUT":
        resp = requests.put(url, headers=headers, json=json_data)
    elif method == "DELETE":
        resp = requests.delete(url, headers=headers)
    else:
        raise ValueError("Method tidak didukung")
    return resp

@app.post("/login")
async def login(login: LoginRequest):
    try:
        session = supabase.auth.sign_in_with_password({
            "email": login.email,
            "password": login.password
        })
        return {"access_token": session.session.access_token, "token_type": "bearer"}
    except Exception as e:
        raise HTTPException(status_code=401, detail="Email atau password salah")

@app.get("/mahasiswa", response_model=List[Mahasiswa])
async def get_mahasiswa(user=Depends(get_current_user), token: str = Depends(lambda cred: cred.credentials)):
    resp = supabase_request("GET", f"{TABLE}?select=*", token)
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return resp.json()

@app.post("/mahasiswa", response_model=Mahasiswa)
async def create_mahasiswa(m: MahasiswaCreate, user=Depends(get_current_user), token: str = Depends(lambda cred: cred.credentials)):
    resp = supabase_request("POST", TABLE, token, json_data=m.dict())
    if resp.status_code != 201:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    result = resp.json()
    if result:
        return Mahasiswa(**result[0])
    raise HTTPException(status_code=500, detail="Gagal menyimpan")

@app.put("/mahasiswa/{mahasiswa_id}")
async def update_mahasiswa(mahasiswa_id: int, m: MahasiswaCreate, user=Depends(get_current_user), token: str = Depends(lambda cred: cred.credentials)):
    path = f"{TABLE}?id=eq.{mahasiswa_id}"
    resp = supabase_request("PUT", path, token, json_data=m.dict())
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    get_resp = supabase_request("GET", f"{TABLE}?id=eq.{mahasiswa_id}", token)
    if get_resp.status_code == 200 and get_resp.json():
        return get_resp.json()[0]
    raise HTTPException(status_code=404, detail="ID tidak ditemukan")

@app.delete("/mahasiswa/{mahasiswa_id}")
async def delete_mahasiswa(mahasiswa_id: int, user=Depends(get_current_user), token: str = Depends(lambda cred: cred.credentials)):
    path = f"{TABLE}?id=eq.{mahasiswa_id}"
    resp = supabase_request("DELETE", path, token)
    if resp.status_code != 204:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return {"message": f"Mahasiswa dengan id {mahasiswa_id} telah dihapus"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)