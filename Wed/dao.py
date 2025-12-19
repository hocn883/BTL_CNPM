from Models import TrangThaiDatPhong
from _init_ import app,db
from sqlalchemy import or_
import json
from datetime import datetime, timedelta
import os
import hashlib
from Models import PhongHat ,User,KhachHang,DatPhong,LoaiPhong
def load_Loaiphong():
    with open("data/loaiphong.json", encoding="utf-8") as f:
     return json.load(f)
def load_phong():
    return PhongHat.query.all()
def get_user_by_id(d):
    return User.query.get(id)
def check_login(username,password):
    return KhachHang.query.filter_by(username=username,password=password).first()
def add_KH(ten, sdt, email, username, password):
    existed = KhachHang.query.filter(
        or_(KhachHang.sdt == sdt,
            KhachHang.ten == ten,
            KhachHang.email == email,
            KhachHang.username == username
        )
    ).first()
    if existed:
        return None
    u = KhachHang(ten=ten, sdt=sdt, email=email, username=username)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return u
def search_phongTrong(start_dt, end_dt, suc_chua):
    suc_chua = int(suc_chua)
    k = (
        DatPhong.query
        .filter(
            DatPhong.thoi_gian_bat_dau < end_dt,
            DatPhong.thoi_gian_ket_thuc > start_dt
        ).filter(DatPhong.trang_thai==TrangThaiDatPhong.Xac_Nhan)
        .with_entities(DatPhong.ma_phong)
        .subquery()
    )
    return (
        PhongHat.query
        .filter(~PhongHat.id.in_(k))
        .filter(PhongHat.suc_chua >= suc_chua)
        .all()
    )
def check_phongTrong(now,loaiphong):
    m = 30
    bat_dau = now - timedelta(minutes=m)
    ket_thuc = now + timedelta(minutes=m)
    print(bat_dau, ket_thuc)

    k= (
        DatPhong.query
        .filter(
            DatPhong.thoi_gian_bat_dau < ket_thuc,
            DatPhong.thoi_gian_ket_thuc > bat_dau
        ).filter(DatPhong.trang_thai==TrangThaiDatPhong.Xac_Nhan)
        .with_entities(DatPhong.ma_phong)
        .subquery()
    )
    return (
        PhongHat.query
        .filter(~PhongHat.id.in_(k))
        .filter(PhongHat.loai_phong == LoaiPhong[str(loaiphong)])
        .first()
    )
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