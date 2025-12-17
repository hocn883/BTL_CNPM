import hashlib
from datetime import datetime
import enum
from enum import Enum

from _init_ import db, app
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship


class BaseModel(db.Model):
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class Role(enum.Enum):
    ADMIN = 0
    USER = 1


class User(BaseModel, UserMixin):
    __abstract__ = True
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    def set_password(self, raw_password: str):
        self.password = hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def check_password(self, raw_password: str) -> bool:
        return self.password == hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class KhachHang(User):
    ten = Column(String(100), nullable=False)
    sdt = Column(String(20))
    email = Column(String(100))
    dat_phongs = relationship("DatPhong", backref="khachhang")
    the_thanh_vien = relationship("TheThanhVien", backref="khachhang", uselist=False)


class NhanVien(User):
    ten_nv = Column(String(100), nullable=False)
    userrole = Column(db.Enum(Role), default=Role.USER, nullable=False)
    hoa_dons = relationship("HoaDon", backref="nhanvien")

class TrangThaiPhong(Enum):
    Trong=1
    HoatDong=2
class LoaiPhong(Enum):
    Vip=1
    Family=2
    standard=3
class PhongHat(BaseModel):
    ten_phong = Column(String(100), nullable=False)
    suc_chua = Column(Integer, default=0)
    trang_thai = Column(db.Enum(TrangThaiPhong),default=TrangThaiPhong.Trong)
    gia_theo_gio = Column(Float, default=0.0)
    loai_phong=Column(db.Enum(LoaiPhong),default=LoaiPhong.standard)
    img=Column(String(500),default="img1.jpg")
    dat_phongs = relationship("DatPhong", backref="phonghat")


class DatPhong(BaseModel):
    ma_phong = Column(Integer, ForeignKey("phong_hat.id"), nullable=False)
    ma_kh = Column(Integer, ForeignKey("khach_hang.id"), nullable=False)
    thoi_gian_bat_dau = Column(DateTime, default=datetime.utcnow, nullable=False)
    thoi_gian_ket_thuc = Column(DateTime, nullable=True)
    so_nguoi = Column(Integer, default=1)
    trang_thai = Column(String(50), default="ChoXacNhan")
    mon_an_phongs = relationship("MonAnPhong", backref="datphong")
    hoa_don = relationship("HoaDon", backref="datphong", uselist=False)  # 1 đặt phòng -> 1 hóa đơn (nếu bạn muốn)


class HoaDon(BaseModel):
    ma_dat_phong = Column(Integer, ForeignKey("dat_phong.id"), nullable=False, unique=True)
    ma_nv = Column(Integer, ForeignKey("nhan_vien.id"), nullable=True)
    thoi_gian_lap = Column(DateTime, default=datetime.utcnow)
    tong_tien = Column(Float, default=0.0)
    giam_gia = Column(Float, default=0.0)
    vat = Column(Float, default=0.0)
    tong_thanh_toan = Column(Float, default=0.0)

class MonAn(BaseModel):
    ten_mon = Column(String(100), nullable=False)
    so_luong = Column(Integer, default=0)
    gia_niem_yet = Column(Float, default=0.0)

    mon_an_phongs = relationship("MonAnPhong", backref="monan")


class MonAnPhong(BaseModel):
    ma_dat_phong = Column(Integer, ForeignKey("dat_phong.id"), nullable=False)
    ma_mon = Column(Integer, ForeignKey("mon_an.id"), nullable=False)

    so_luong = Column(Integer, default=1)
    thoi_gian_goi = Column(DateTime, default=datetime.utcnow)
    thanh_tien = Column(Float, default=0.0)


class TheThanhVien(BaseModel):
    ma_kh = Column(Integer, ForeignKey( "khach_hang.id"), unique=True, nullable=False)
    ngay_cap = Column(DateTime, default=datetime.utcnow)
    diem_tich_luy = Column(Integer, default=0)

    lich_su = relationship("LichSuDungThe", backref="thethanhvien")


class LichSuDungThe(BaseModel):
    ma_the = Column(Integer, ForeignKey("the_thanh_vien.id"), nullable=False)
    hoa_don_id = Column(Integer, ForeignKey("hoa_don.id"), unique=True, nullable=False)

    ngay_su_dung = Column(DateTime, default=datetime.utcnow)
    so_tien_giam = Column(Integer, default=0)

    hoa_don = relationship("HoaDon", backref="lich_su_dung_the", uselist=False)


if __name__ == "__main__":
    with app.app_context():
        u=PhongHat(ten_phong="Phòng Gia Đình 1", suc_chua="12",gia_theo_gio="340",loai_phong=LoaiPhong.Family,img="img3.jpg")
        db.session.add(u)
        db.session.commit()







