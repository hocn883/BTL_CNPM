import json
from Models import KhachHang,NhanVien
def load_Loaiphong():
    with open("data/loaiphong.json", encoding="utf-8") as f:
     return json.load(f)
def get_KhachHang(username,password):
    return KhachHang.query.filter(KhachHang.username.__eq__(username),KhachHang.password.__eq__(password))
def get_KhachHang(id):
    return KhachHang.query.get(id)