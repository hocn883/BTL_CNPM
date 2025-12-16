from _init_ import app,db
from sqlalchemy import or_
import json
import os
import hashlib
from Models import PhongHat ,User,KhachHang
def load_Loaiphong():
    with open("data/loaiphong.json", encoding="utf-8") as f:
     return json.load(f)
def load_phong():
    return PhongHat.query.all()
def get_user_by_id(d):
    return User.query.get(id)
def check_login(username,password):
    return KhachHang.query.filter_by(username=username,password=password).first()
def add_KH(ten,sdt,email,username,password):
    u = KhachHang.query.filter(
        or_(KhachHang.ten==ten,
            KhachHang.sdt == sdt,
            KhachHang.email == email,
            KhachHang.username == username,
        )
    ).first()
    if u:
        return u
    u=KhachHang(ten=ten,sdt=sdt,email=email,username=username)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return None
def get_phong_by_id(id):
    return PhongHat.query.get(id)
def kiemtraTrung(user):
        if KhachHang.query.filter_by(ten=user.ten).first():
            return "Tên"
        if KhachHang.query.filter_by(username=user.username).first():
            return "Tên đăng nhập"
        if KhachHang.query.filter_by(email=user.email).first():
            return "Email"
        if KhachHang.query.filter_by(sdt=user.sdt).first():
            return "Số điện thoại"
        return None