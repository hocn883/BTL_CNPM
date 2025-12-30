import hashlib
from datetime import datetime, timedelta

from flask import render_template, request, redirect, url_for, jsonify
from flask_login import login_user, current_user, logout_user, login_required

from . import Time, dao
from Wed.Models import (PhongHat, KhachHang, NhanVien, DatPhong, TheThanhVien,
					TrangThaiDatPhong, MonAn)
from Wed.admin.views import MonAnAdmin, DashboardView, PhongHatAdmin, KhachHangAdmin, NhanVienAdmin
from flask_admin import Admin
from Wed._init_ import app, login, db
from Wed.cap_nhat_phong import cap_nhat_trang_thai
import hashlib
from datetime import datetime, timedelta

from flask import render_template, request, redirect, url_for, jsonify
from flask_login import login_user, current_user, logout_user, login_required

import dao
from Models import PhongHat, KhachHang, NhanVien, DatPhong, TrangThaiPhong, TheThanhVien, \
	TrangThaiDatPhong, \
	MonAn, MonAnPhong, HoaDon, LichSuDungThe
from Wed import Time
from Wed.cap_nhat_phong import cap_nhat_trang_thai
from _init_ import app, login, db


@app.route("/", methods=["GET", "POST"])
def index():
    if isinstance(current_user, NhanVien):
        return redirect(url_for('nhanvien'))
    cate = dao.load_Loaiphong()
    phongs = None
    sl_nguoi = None
    start_time = None
    date = None
    hours = None
    err_msg = None
    if request.method == "POST":
        sl_nguoi = request.form.get("sl_nguoi")
        start_time = request.form.get("start_time")
        date = request.form.get("date")
        hours = request.form.get("hours")
        hours = int(request.form.get("hours", "1"))
        start_dt = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
        #if start_dt< datetime.now():
           #return render_template("index.html",err_msg="Vui lòng chọn đúng thời gian!")
        end_dt = start_dt + timedelta(hours=hours)
        phongs = dao.search_phongTrong(start_dt, end_dt, sl_nguoi)
        if not phongs:
            err_msg = "Không tìm thấy phòng trống!!"
        cate = None
    return render_template("index.html", cate=cate, phongs=phongs, sl_nguoi=sl_nguoi, start_time=start_time, date=date,
                           hours=hours, err_msg=err_msg)


@app.route("/datlich", methods=["GET", "POST"])
def datlich():
	id = request.args.get("phong_id")
	phong = dao.get_phong_by_id(id)
	hours = request.args.get("hours", type=float)
	date = request.args.get("date")
	time_slot = request.args.get("start_time")
	if request.method == "POST":
		return redirect(
			url_for("step03", id=id, phong=phong, hours=hours, date=date, time_slot=time_slot))
	return render_template("step2.html", p=phong, hours=hours, date=date, time_slot=time_slot)


@app.route("/Login", methods=["GET", "POST"])
def Login():
	err_msg = None
	if request.method == "POST":
		username = request.form.get("username")
		password = request.form.get("password")
		user1 = dao.check_login(username, hashlib.sha256(password.encode("utf-8")).hexdigest())
		if user1:
			login_user(user1)
			print(current_user.__class__.__name__)
			return redirect(url_for("index"))
		else:
			err_msg = "Sai tài khoản hoặc mật khẩu!"

	return render_template("login.html", err_msg=err_msg)


@app.route("/Login_nhanvien", methods=["GET", "POST"])
def Login_nhanvien():
	err_msg = None
	if request.method == "POST":
		username = request.form.get("username")
		password = request.form.get("password")
		user1 = dao.check_login_nhanvien(username,
										 hashlib.sha256(password.encode("utf-8")).hexdigest())
		if user1:
			login_user(user1)
			return redirect(url_for("nhanvien"))
		else:
			err_msg = "Sai tài khoản hoặc mật khẩu!"

	return render_template("login.html", err_msg=err_msg)


@app.route("/create", methods=["GET", "POST"])
def create():
	err_msg = None
	if request.method == "POST":
		data = request.form
		required = ["name", "sdt", "email", "username", "password", "confirm"]
		if not all(data.get(f) for f in required):
			err_msg = "Vui lòng điền đầy đủ thông tin!"
			return render_template("create.html", err_msg=err_msg)
		if data.get("password") != data.get("confirm"):
			err_msg = "Mật khẩu xác nhận không chính xác!"
			return render_template("create.html", err_msg=err_msg)
		ok = dao.add_KH(data["name"], data["sdt"], data["email"], data["username"],
						data["password"])
		if ok:
			err_msg = "Đăng ký hoàn tất!"
			the_tv = TheThanhVien(ma_kh=ok.id)
			db.session.add(the_tv)
			db.session.commit()
		else:
			err_msg = "Thông tin đăng nhập đã có người sử dụng!!"

	return render_template("create.html", err_msg=err_msg)


@app.route("/logout")
def logout():
	logout_user()
	return redirect(url_for("index"))


@app.route("/Home")
def Home():
	ds = DatPhong.query.filter_by(ma_kh=current_user.id,
								  trang_thai=TrangThaiDatPhong.Xac_Nhan).all()
	ds2 = DatPhong.query.filter_by(ma_kh=current_user.id, trang_thai=TrangThaiDatPhong.Da_Huy).all()
	return render_template("Home.html", ds=ds, ds2=ds2)


@app.route("/datphong/<string:loaiphong>", methods=["GET", "POST"])
def datphong(loaiphong):
	err_msg = None
	if not current_user.is_authenticated:
		return redirect(url_for("Login"))
	now = datetime.now()
	today = now.strftime("%Y-%m-%d")
	hour = now.strftime("%H:00")
	hour = Time.lamtron(hour)
	start_time = datetime.strptime(
		f"{today} {hour}",
		"%Y-%m-%d %H:%M"
	)
	phong = dao.check_phongTrong(start_time, loaiphong)
	if not phong:
		return render_template("index.html",
							   err_msg="Rất tiếc, hiện tại không có phòng phù hợp với lựa chọn của bạn. Vui lòng thử lại khung giờ hoặc ngày khác.")
	else:
		id = phong.id
	if request.method == "POST":
		hours = request.form.get("hours", "1")
		date = (request.form.get("date") or "").strip()
		time_slot = (request.form.get("time_slot") or "").strip()
		try:
			hours = int(hours)
		except ValueError:
			hours = 1
		if not date or not time_slot or time_slot == "Chọn khung giờ":
			err_msg = "Vui lòng chọn đầy đủ thông tin!"
		else:
			return redirect(url_for("step02", id=id, hours=hours, date=date, time_slot=time_slot))
	return render_template("phonghat.html", p=phong, err_msg=err_msg, today=today, hours=hour)


@app.route("/step02", methods=["GET", "POST"])
def step02():
	id = request.args.get("id")
	phong = dao.get_phong_by_id(id)
	hours = request.args.get("hours", type=float)
	date = request.args.get("date")
	time_slot = request.args.get("time_slot")
	if request.method == "POST":
		return redirect(
			url_for("step03", id=id, phong=phong, hours=hours, date=date, time_slot=time_slot))
	return render_template("step2.html", p=phong, hours=hours, date=date, time_slot=time_slot)


@app.route("/api/datphong", methods=["GET", "POST"])
def api_datphong():
	id = request.json.get("id")
	time_slot = request.json.get("time_slot")
	date = request.json.get("date")
	hours = request.json.get("hours")
	start_dt = datetime.strptime(f"{date} {time_slot}", "%Y-%m-%d %H:%M")
	end_dt = start_dt + timedelta(hours=hours)
	p = dao.get_phong_by_id(id)
	dat_phong = DatPhong(ma_phong=id, ma_kh=current_user.id, thoi_gian_bat_dau=start_dt,
						 thoi_gian_ket_thuc=end_dt)
	db.session.add(dat_phong)
	db.session.commit()
	return jsonify({})


@app.route("/api/huyphong/<int:huyphongId>/delete", methods=["POST"])
@login_required
def api_delete_datphong(huyphongId):
	dp = DatPhong.query.get(huyphongId)
	dp.trang_thai = TrangThaiDatPhong.Da_Huy
	db.session.commit()
	return jsonify(ok=True), 200


@app.route("/step3", methods=["GET", "POST"])
def step03():
	id = request.args.get("id")
	phong = dao.get_phong_by_id(id)
	hours = request.args.get("hours", type=float)
	date = request.args.get("date")
	time_slot = request.args.get("time_slot")
	return render_template("step3.html", p=phong, hours=hours, date=date, time_slot=time_slot)


@app.route("/khachhang")
def khachhang():
	return render_template("Home.html")


@app.route("/nhanvien")
def nhanvien():
	if not isinstance(current_user, NhanVien):
		return redirect(url_for('index'))

	cap_nhat_trang_thai()
	phongs = PhongHat.query.all()
	mons = MonAn.query.all()

	for p in phongs:
		p.don_dang_hoat_dong = None
		for dp in p.dat_phongs:
			if dp.trang_thai == TrangThaiDatPhong.Xac_Nhan:
				p.don_dang_hoat_dong = dp
				break

		if p.don_dang_hoat_dong:
			# Gọi hàm tính toán chung
			bill = tinh_toan_hoa_don(p.don_dang_hoat_dong)

			# Gán dữ liệu vào object để hiển thị ra HTML
			p.bill_info = bill

	count_phong = dao.count_PhongHat()
	count_phonghat = dao.count_PhongHatTrong()
	count_phonghat_hoatdong = dao.count_PhongDangHoatDong()

	return render_template("nhanvien.html", phong=phongs, count_phong=count_phong,
						   count_phonghat=count_phonghat,
						   count_phonghat_hoatdong=count_phonghat_hoatdong, mons=mons)


@login.user_loader
def load_user(id):
	u = KhachHang.query.get(int(id))
	if u:
		return u
	return NhanVien.query.get(int(id))


def tinh_toan_hoa_don(don_dat_phong):
	# A. Tính tiền phòng
	now = datetime.now()
	duration = now - don_dat_phong.thoi_gian_bat_dau
	hours = duration.total_seconds() / 3600
	tien_phong = int(hours * don_dat_phong.phonghat.gia_theo_gio * 1000)

	# B. Tính tiền ăn (Dịch vụ) - Yêu cầu 2
	tien_an = 0
	ds_mon = []
	for item in don_dat_phong.mon_an_phongs:
		thanh_tien_mon = item.so_luong * item.monan.gia_niem_yet * 1000
		tien_an += thanh_tien_mon
		ds_mon.append({
			"id": item.monan.id,
			"ten": item.monan.ten_mon,
			"sl": item.so_luong,
			"gia": thanh_tien_mon
		})

	tong_tam_tinh = tien_phong + tien_an

	# C. Tính giảm giá (Khách thân thiết) - Yêu cầu 5
	giam_gia = 0
	# Nếu khách đặt >= 10 lần trong tháng (bao gồm cả đơn này)
	# Lưu ý: logic đếm cần tùy chỉnh nếu đơn hiện tại chưa tính là hoàn thành
	so_luot = dao.dem_so_luot_dat_trong_thang(don_dat_phong.ma_kh)
	if so_luot >= 10:
		giam_gia = int(tong_tam_tinh * 0.05)  # Giảm 5%

	tien_sau_giam = tong_tam_tinh - giam_gia

	# D. Tính VAT 10% - Yêu cầu 3
	vat = int(tien_sau_giam * 0.1)

	# E. Tổng thanh toán cuối cùng
	tong_thanh_toan = tien_sau_giam + vat

	return {
		"tien_phong": tien_phong,
		"tien_an": tien_an,
		"ds_mon": ds_mon,
		"tong_tam_tinh": tong_tam_tinh,
		"giam_gia": giam_gia,
		"vat": vat,
		"tong_thanh_toan": tong_thanh_toan
	}


@app.route("/api/them_mon", methods=["POST"])
@login_required
def api_them_mon():
	try:
		data = request.json
		dat_phong_id = data.get("dat_phong_id")
		mon_an_id = data.get("mon_an_id")
		so_luong = int(data.get("so_luong", 1))

		# Kiểm tra đơn
		dp = DatPhong.query.get(dat_phong_id)
		if not dp or dp.trang_thai != TrangThaiDatPhong.Xac_Nhan:
			return jsonify({"ok": False, "msg": "Đơn phòng không hợp lệ"}), 400

		# Kiểm tra xem món này đã được gọi trong đơn này chưa để cộng dồn
		existing_item = MonAnPhong.query.filter_by(ma_dat_phong=dat_phong_id,
												   ma_mon=mon_an_id).first()

		if existing_item:
			existing_item.so_luong += so_luong
		else:
			# Tạo mới (Lưu ý: dùng 'ma_mon' như trong Model)
			new_item = MonAnPhong(ma_dat_phong=dat_phong_id, ma_mon=mon_an_id, so_luong=so_luong)
			db.session.add(new_item)

		db.session.commit()
		return jsonify({"ok": True, "msg": "Thêm món thành công"})
	except Exception as e:
		print(e)
		return jsonify({"ok": False, "msg": "Lỗi server"}), 500


@app.route("/api/thanh_toan_hoan_tat", methods=["POST"])
@login_required
def api_thanh_toan_hoan_tat():
	try:
		data = request.json
		dat_phong_id = data.get("dat_phong_id")

		dp = DatPhong.query.get(dat_phong_id)
		if not dp:
			return jsonify({"ok": False, "msg": "Không tìm thấy đơn"}), 400

		# Tính toán lại lần cuối
		bill_data = tinh_toan_hoa_don(dp)

		# 1. Chốt giờ
		dp.thoi_gian_ket_thuc = datetime.now()

		# 2. Tạo Hóa Đơn (Lưu đầy đủ để làm Báo cáo - Yêu cầu 4)
		hoa_don = HoaDon(
			ma_dat_phong=dp.id,
			ma_nv=current_user.id,
			thoi_gian_lap=datetime.now(),
			tong_tien=bill_data["tong_tam_tinh"],  # Tiền trước thuế/giảm giá
			giam_gia=bill_data["giam_gia"],  # Tiền giảm
			vat=bill_data["vat"],  # Tiền thuế
			tong_thanh_toan=bill_data["tong_thanh_toan"]  # Tiền khách trả
		)
		db.session.add(hoa_don)
		db.session.flush()  # Để lấy hoa_don.id ngay lập tức

		# 3. Lưu lịch sử thẻ (Nếu có giảm giá) - Yêu cầu 5
		if bill_data["giam_gia"] > 0:
			# Kiểm tra xem khách có thẻ chưa, nếu chưa thì tạo (tùy logic)
			the = dp.khachhang.the_thanh_vien
			if the:
				ls = LichSuDungThe(
					ma_the=the.id,
					hoa_don_id=hoa_don.id,
					ngay_su_dung=datetime.now(),
					so_tien_giam=bill_data["giam_gia"]
				)
				db.session.add(ls)

		# 4. Cập nhật trạng thái
		dp.trang_thai = TrangThaiDatPhong.Hoan_Thanh
		dp.phonghat.trang_thai = TrangThaiPhong.Trong

		db.session.commit()
		return jsonify({"ok": True})

	except Exception as e:
		print(f"Lỗi thanh toán: {e}")
		db.session.rollback()
		return jsonify({"ok": False, "msg": str(e)}), 500


@app.route("/api/xoa_mon", methods=["POST"])
@login_required
def api_xoa_mon():
	try:
		data = request.json
		dat_phong_id = data.get("dat_phong_id")
		mon_an_id = data.get("mon_an_id")

		# Tìm món ăn trong bảng MonAnPhong để xóa
		item = MonAnPhong.query.filter_by(ma_dat_phong=dat_phong_id, ma_mon=mon_an_id).first()

		if item:
			db.session.delete(item)
			db.session.commit()
			return jsonify({"ok": True, "msg": "Đã xóa món"})
		else:
			return jsonify({"ok": False, "msg": "Không tìm thấy món trong đơn"}), 404

	except Exception as e:
		print(e)
		return jsonify({"ok": False, "msg": "Lỗi server"}), 500


admin = Admin(app=app, index_view=DashboardView(name="Dashboard"))

# admin.add_view(DashboardView(name="Dashboard", endpoint="dashboard"))
admin.add_view(PhongHatAdmin(PhongHat, db.session, name="Phòng hát"))
admin.add_view(KhachHangAdmin(KhachHang, db.session, name="Khách hàng"))
admin.add_view(NhanVienAdmin(NhanVien, db.session, name="Nhân viên"))
admin.add_view(MonAnAdmin(MonAn, db.session, name="Món ăn"))

if __name__ == "__main__":
	app.run(debug=True)
