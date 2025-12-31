import json
import json
import os
from datetime import datetime, timedelta

from sqlalchemy import or_, extract, func

from Wed.Models import HoaDon
from Wed.Models import PhongHat, User, KhachHang, DatPhong, LoaiPhong, TrangThaiDatPhong, NhanVien, \
	TrangThaiPhong
from Wed._init_ import db


def load_Loaiphong():
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "loaiphong.json"),
			  encoding="utf-8") as f:
		return json.load(f)


def load_phong():
	return PhongHat.query.all()


def get_user_by_id(d):
	return User.query.get(id)


def check_login(username, password):
	return KhachHang.query.filter_by(username=username, password=password).first()


def check_login_nhanvien(username, password):
	return NhanVien.query.filter_by(username=username, password=password).first()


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


from sqlalchemy import or_

def search_phongTrong(start_dt, end_dt, suc_chua):
    suc_chua = int(suc_chua)

    k = (
        DatPhong.query
        .filter(
            DatPhong.thoi_gian_bat_dau < end_dt,
            DatPhong.thoi_gian_ket_thuc > start_dt
        )
        .filter(
            DatPhong.trang_thai.in_([
                TrangThaiDatPhong.Xac_Nhan,
                TrangThaiDatPhong.Dang_Hoat_Dong
            ])
        )
        .with_entities(DatPhong.ma_phong)
        .subquery()
    )

    return (
        PhongHat.query
        .filter(~PhongHat.id.in_(k))
        .filter(PhongHat.suc_chua >= suc_chua)
        .all()
    )



def kiemtra_DP():
        now = datetime.now()

        ds_don = DatPhong.query.filter(
            DatPhong.trang_thai == TrangThaiDatPhong.Xac_Nhan
        ).all()

        for dp in ds_don:
            if dp.thoi_gian_bat_dau <= now <= dp.thoi_gian_ket_thuc:
                dp.trang_thai = TrangThaiDatPhong.Dang_Hoat_Dong
            elif timedelta(0) <= (dp.thoi_gian_bat_dau - now) <= timedelta(minutes=30):
                dp.trang_thai = TrangThaiDatPhong.Dang_Hoat_Dong

        db.session.commit()


from datetime import timedelta

def check_phongTrong(now, loaiphong):
    m = 30
    bat_dau = now - timedelta(minutes=m)
    ket_thuc = now + timedelta(minutes=m)

    k = (
        DatPhong.query
        .filter(
            DatPhong.thoi_gian_bat_dau < ket_thuc,
            DatPhong.thoi_gian_ket_thuc > bat_dau
        )
        .filter(
            DatPhong.trang_thai.in_([
                TrangThaiDatPhong.Xac_Nhan,
                TrangThaiDatPhong.Dang_Hoat_Dong
            ])
        )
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


def lay_don_dang_hoat_dong_cua_phong(phong_id):
	now = datetime.now()

	return (
		DatPhong.query
		.filter(
			DatPhong.ma_phong == phong_id,
			DatPhong.trang_thai == TrangThaiDatPhong.Xac_Nhan,
            DatPhong.trang_thai==TrangThaiDatPhong.Dang_Hoat_Dong,
			DatPhong.thoi_gian_bat_dau <= now,
			or_(
				DatPhong.thoi_gian_ket_thuc == None,
				DatPhong.thoi_gian_ket_thuc > now
			)
		)
		.first()
	)


def count_PhongHat():
	return PhongHat.query.count()


def count_PhongHatTrong():
	return PhongHat.query.filter_by(trang_thai=TrangThaiPhong.Trong).count()


def count_PhongDangHoatDong():
	return count_PhongHat() - count_PhongHatTrong()


def count_DatPhong_XacNhan():
	return DatPhong.query.filter(
		DatPhong.trang_thai != TrangThaiDatPhong.Da_Huy
	).count()


def tong_doanh_thu():
	return sum(h.tong_thanh_toan for h in HoaDon.query.all())


def dem_so_luot_dat_trong_thang(ma_kh):
	today = datetime.now()
	count = DatPhong.query.filter(
		DatPhong.ma_kh == ma_kh,
		extract('month', DatPhong.thoi_gian_bat_dau) == today.month,
		extract('year', DatPhong.thoi_gian_bat_dau) == today.year,
		DatPhong.trang_thai != TrangThaiDatPhong.Da_Huy  # Chỉ tính đơn thành công
	).count()
	return count


def thong_ke_doanh_thu_phong_hom_nay():
	today = datetime.now().date()
	return (
		db.session.query(
			PhongHat.ten_phong,
			func.sum(HoaDon.tong_thanh_toan)
		)
		.join(DatPhong, HoaDon.ma_dat_phong == DatPhong.id)
		.join(PhongHat, DatPhong.ma_phong == PhongHat.id)
		.filter(func.date(HoaDon.thoi_gian_lap) == today)
		.group_by(PhongHat.ten_phong)
		.all()
	)


def thong_ke_doanh_thu_7_ngay():
	today = datetime.now().date()
	start_date = today - timedelta(days=6)

	results = (
		db.session.query(
			func.date(HoaDon.thoi_gian_lap),
			func.sum(HoaDon.tong_thanh_toan)
		)
		.filter(func.date(HoaDon.thoi_gian_lap) >= start_date)
		.group_by(func.date(HoaDon.thoi_gian_lap))
		.order_by(func.date(HoaDon.thoi_gian_lap))
		.all()
	)
	return results


def tong_doanh_thu_tuan():
	today = datetime.now()
	start_week = today - timedelta(days=today.weekday())

	result = db.session.query(func.sum(HoaDon.tong_thanh_toan)) \
		.filter(HoaDon.thoi_gian_lap >= start_week).scalar()

	return result if result else 0


def thong_ke_doanh_thu_theo_loai_phong():
	return (
		db.session.query(
			PhongHat.loai_phong,
			func.sum(HoaDon.tong_thanh_toan)
		)
		.join(DatPhong, HoaDon.ma_dat_phong == DatPhong.id)
		.join(PhongHat, DatPhong.ma_phong == PhongHat.id)
		.group_by(PhongHat.loai_phong)
		.all()
	)
