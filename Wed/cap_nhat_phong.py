from sqlalchemy import exists, and_,or_,update
from Wed._init_ import db,app
from datetime import datetime
from Wed.Models import DatPhong,PhongHat,TrangThaiDatPhong,TrangThaiPhong

def cap_nhat_trang_thai():
    now = datetime.now()
    PhongHat.query.update({
        PhongHat.trang_thai: TrangThaiPhong.Trong
    })
    phong_dang_hoat_dong = (
        db.session.query(PhongHat)
        .join(DatPhong, DatPhong.ma_phong == PhongHat.id)
        .filter(
            DatPhong.trang_thai == TrangThaiDatPhong.Xac_Nhan,
            DatPhong.thoi_gian_bat_dau <= now,
            DatPhong.thoi_gian_ket_thuc >now
        )
        .all()
    )
    for phong in phong_dang_hoat_dong:
        phong.trang_thai = TrangThaiPhong.HoatDong
    db.session.commit()