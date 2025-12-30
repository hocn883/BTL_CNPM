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


@app.route("/", methods=["GET", "POST"])
def index():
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
		# if start_dt< datetime.now():
		# return render_template("dashboard.html",err_msg="Vui lòng chọn đúng thời gian!")
		end_dt = start_dt + timedelta(hours=hours)
		phongs = dao.search_phongTrong(start_dt, end_dt, sl_nguoi)
		if not phongs:
			err_msg = "Không tìm thấy phòng trống!!"
		cate = None
	return render_template("index.html", cate=cate, phongs=phongs, sl_nguoi=sl_nguoi,
						   start_time=start_time, date=date,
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
	data = request.json

	# Lấy dữ liệu từ client gửi lên
	ma_phong = data.get("id")
	time_slot = data.get("time_slot")
	date_str = data.get("date")

	# Ép kiểu hours về số nguyên (mặc định là 1 nếu lỗi)
	try:
		hours = int(data.get("hours"))
	except (ValueError, TypeError):
		hours = 1

	# Xử lý thời gian bắt đầu và kết thúc
	try:
		start_dt = datetime.strptime(f"{date_str} {time_slot}", "%Y-%m-%d %H:%M")
		end_dt = start_dt + timedelta(hours=hours)
	except ValueError:
		return jsonify({"ok": False, "message": "Lỗi định dạng thời gian"}), 400

	# Tạo đối tượng DatPhong với trạng thái ĐÃ XÁC NHẬN
	dat_phong = DatPhong(
		ma_phong=ma_phong,
		ma_kh=current_user.id,
		thoi_gian_bat_dau=start_dt,
		thoi_gian_ket_thuc=end_dt,
		trang_thai=TrangThaiDatPhong.Xac_Nhan  # Quan trọng: Xác nhận luôn để hiện lên lịch
	)

	db.session.add(dat_phong)
	db.session.commit()

	# Trả về tín hiệu thành công
	return jsonify({"ok": True})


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
	phong = PhongHat.query.all()
	mon = MonAn.query.all()
	for p in phong:
		p.don_dang_hoat_dong = dao.lay_don_dang_hoat_dong_cua_phong(p.id)
	count_phong = dao.count_PhongHat()
	count_phonghat = dao.count_PhongHatTrong()
	count_phonghat_hoatdong = dao.count_PhongDangHoatDong()
	return render_template("nhanvien.html", phong=phong, count_phong=count_phong,
						   count_phonghat=count_phonghat,
						   count_phonghat_hoatdong=count_phonghat_hoatdong, mons=mon)


@login.user_loader
def load_user(id):
	u = KhachHang.query.get(int(id))
	if u:
		return u
	return NhanVien.query.get(int(id))


admin = Admin(app=app, index_view=DashboardView(name="Dashboard"))

# admin.add_view(DashboardView(name="Dashboard", endpoint="dashboard"))
admin.add_view(PhongHatAdmin(PhongHat, db.session, name="Phòng hát"))
admin.add_view(KhachHangAdmin(KhachHang, db.session, name="Khách hàng"))
admin.add_view(NhanVienAdmin(NhanVien, db.session, name="Nhân viên"))
admin.add_view(MonAnAdmin(MonAn, db.session, name="Món ăn"))

if __name__ == "__main__":
	app.run(debug=True)
