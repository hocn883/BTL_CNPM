import hashlib
from datetime import datetime, timedelta

import stripe
from flask import render_template, request, redirect, url_for, jsonify
from flask_admin import Admin
from flask_login import login_user, current_user, logout_user, login_required
from sqlalchemy import or_

from Wed import Time
from Wed import dao
from Wed.Models import (PhongHat, KhachHang, NhanVien, DatPhong, TrangThaiPhong, TheThanhVien, \
						TrangThaiDatPhong, MonAn, MonAnPhong, HoaDon, LichSuDungThe)
from Wed._init_ import app, login, db
from Wed.admin.views import MonAnAdmin, DashboardView, PhongHatAdmin, KhachHangAdmin, NhanVienAdmin, \
	HoaDonAdmin
from Wed.cap_nhat_phong import cap_nhat_trang_thai

stripe.api_key = "sk_test_51RRsxBFKK0PRMxnkSbNoedV5SFNq0gRh4O5tpeNnG6mVUBISV7Yt8BFYozfkprtJvUdQYWMMTJM8ZkI9V6BDeA6Z00LiEaPDoy"
YOUR_DOMAIN = "http://127.0.0.1:5000"


@app.route('/api/create-stripe-session', methods=['POST'])
def create_stripe_session():
	data = request.json
	hoa_don_id = data.get('hoa_don_id')
	amount = int(data.get('amount'))  # Số tiền VNĐ (Stripe tính VND là số nguyên, không có hào/xu)

	try:
		checkout_session = stripe.checkout.Session.create(
			payment_method_types=['card'],  # Cho phép thanh toán thẻ Visa/Master
			line_items=[{
				'price_data': {
					'currency': 'vnd',  # Tiền tệ VNĐ
					'product_data': {
						'name': f'Thanh toán hóa đơn #{hoa_don_id}',
					},
					'unit_amount': amount,
				},
				'quantity': 1,
			}],
			mode='payment',
			# Sau khi xong, Stripe sẽ chuyển hướng về link này kèm session_id
			success_url=YOUR_DOMAIN + f'/payment-success-stripe?session_id={{CHECKOUT_SESSION_ID}}&order_id={hoa_don_id}',
			cancel_url=YOUR_DOMAIN + '/payment-cancel',
		)
		return jsonify({'url': checkout_session.url})
	except Exception as e:
		return jsonify({'error': str(e)}), 403


# 2. Route Xử lý khi thanh toán THÀNH CÔNG
@app.route('/payment-success-stripe')
def payment_success_stripe():
	session_id = request.args.get('session_id')
	order_id = request.args.get('order_id')

	# Kiểm tra lại với Stripe xem tiền đã thực sự vào chưa (Bảo mật)
	try:
		session = stripe.checkout.Session.retrieve(session_id)
		if session.payment_status == 'paid':
			# === CẬP NHẬT DB ===
			hd = HoaDon.query.get(order_id)
			if hd:
				hd.da_thanh_toan = True
				hd.cong_thanh_toan = 'Stripe'
				hd.ma_giao_dich_online = session.payment_intent  # Lưu mã giao dịch
				db.session.commit()

			return render_template('payment_success.html', msg="Thanh toán thành công qua Stripe!")
	except Exception as e:
		print(e)

	return "Lỗi xác thực thanh toán", 400


# 3. Route Xử lý khi khách HỦY (Bấm quay lại)
@app.route('/payment-cancel')
def payment_cancel():
	return render_template('payment_fail.html', msg="Bạn đã hủy thanh toán.")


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
		# if start_dt< datetime.now():
		# return render_template("index.html",err_msg="Vui lòng chọn đúng thời gian!")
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
    ds = DatPhong.query.filter(
        DatPhong.ma_kh == current_user.id,
        or_(
            DatPhong.trang_thai == TrangThaiDatPhong.Xac_Nhan,
            DatPhong.trang_thai == TrangThaiDatPhong.Dang_Hoat_Dong
        )
    ).all()

    ds2 = DatPhong.query.filter_by(ma_kh=current_user.id, trang_thai=TrangThaiDatPhong.Da_Huy).all()
    dao.kiemtra_DP()

    return render_template("Home.html", ds=ds, ds2=ds2)
#dat lich tim kiem trang buoc 2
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


# Đặt phòng ngay đặt theo lại phòng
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

#buoc thu 2
@app.route("/step02", methods=["GET", "POST"])
def step02():
	id = request.args.get("id")
	phong = dao.get_phong_by_id(id)
	hours = request.args.get("hours", type=float)
	date = request.args.get("date")
	time_slot = request.args.get("time_slot")
	# if request.method == "POST":
	# 	return redirect(
	# 		url_for("step03", id=id, phong=phong, hours=hours, date=date, time_slot=time_slot))
	return render_template("step2.html", p=phong, hours=hours, date=date, time_slot=time_slot)



@app.route("/api/datphong", methods=["GET", "POST"])
def api_datphong():
	# 1. Lấy dữ liệu từ Client
	data = request.json
	id_phong = data.get("phong_id")  # Sửa lại key cho khớp với JS (js gửi phong_id hay id?)
	time_slot = data.get("time_slot")
	date = data.get("date")
	hours = float(data.get("hours"))
	payment_method = data.get("payment_method",
							  "cash")  # Lấy phương thức thanh toán (mặc định cash)

	# 2. Xử lý thời gian
	start_dt = datetime.strptime(f"{date} {time_slot}", "%Y-%m-%d %H:%M")
	end_dt = start_dt + timedelta(hours=hours)

	# 3. Tạo Đặt phòng
	p = dao.get_phong_by_id(id_phong)
	dat_phong = DatPhong(
		ma_phong=id_phong,
		ma_kh=current_user.id,
		thoi_gian_bat_dau=start_dt,
		thoi_gian_ket_thuc=end_dt,
		trang_thai=TrangThaiDatPhong.Xac_Nhan  # Mặc định là đã xác nhận
	)

	db.session.add(dat_phong)
	db.session.flush()  # Quan trọng: Dùng flush() để sinh ID cho dat_phong ngay lập tức mà chưa cần commit

	# 4. Tính tiền và Tạo Hóa đơn (Đây là bước bạn còn thiếu)
	tong_tien = int(hours * p.gia_theo_gio * 1000)

	hoa_don = HoaDon(
		ma_dat_phong=dat_phong.id,
		tong_tien=tong_tien,
		tong_thanh_toan=tong_tien,
		ma_nv=None,  # <--- SỬA THÀNH ma_nv (Vì đặt online chưa có nhân viên)
		cong_thanh_toan=payment_method,
		da_thanh_toan=False
	)

	db.session.add(hoa_don)
	db.session.commit()  # Lưu tất cả vào DB

	# 5. Trả về kết quả
	return jsonify({
		"ok": True,
		"msg": "Đặt phòng thành công",
		"hoa_don_id": hoa_don.id,  # Bây giờ hoa_don đã tồn tại và có ID
		"tong_tien": tong_tien
	})


@app.route("/api/huyphong/<int:huyphongId>", methods=["POST"])
@login_required
def api_delete_datphong(huyphongId):
    flag=None
    dp = DatPhong.query.get(huyphongId)
    dp.trang_thai = TrangThaiDatPhong.Da_Huy
    db.session.commit()
    return jsonify(ok=True)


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

			bill = tinh_toan_hoa_don(p.don_dang_hoat_dong)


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
	now = datetime.now()
	duration = now - don_dat_phong.thoi_gian_bat_dau
	hours = duration.total_seconds() / 3600
	tien_phong = int(hours * don_dat_phong.phonghat.gia_theo_gio * 1000)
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
	giam_gia = 0
	so_luot = dao.dem_so_luot_dat_trong_thang(don_dat_phong.ma_kh)
	if so_luot >= 10:
		giam_gia = int(tong_tam_tinh * 0.05)  # Giảm 5%

	tien_sau_giam = tong_tam_tinh - giam_gia
	vat = int(tien_sau_giam * 0.1)
	tong_gia_tri_thuc_te = tien_sau_giam + vat

	# --- ĐOẠN LOGIC MỚI ---
	tien_da_coc = 0
	cong_thanh_toan_truoc = None

	hd_online = HoaDon.query.filter_by(ma_dat_phong=don_dat_phong.id, da_thanh_toan=True).first()
	if hd_online:
		tien_da_coc = hd_online.tong_thanh_toan
		cong_thanh_toan_truoc = hd_online.cong_thanh_toan

	# Tính toán số tiền khách cần trả thêm
	# Logic cũ: tien_can_thanh_toan = tong_gia_tri_thuc_te - tien_da_coc (Ra số âm)

	# Logic mới: Nếu cọc nhiều hơn bill -> Không trả lại tiền (về 0)
	if tien_da_coc > tong_gia_tri_thuc_te:
		tien_can_thanh_toan = 0
	else:
		tien_can_thanh_toan = tong_gia_tri_thuc_te - tien_da_coc

	return {
		"tien_phong": tien_phong,
		"tien_an": tien_an,
		"ds_mon": ds_mon,
		"tong_tam_tinh": tong_tam_tinh,
		"giam_gia": giam_gia,
		"vat": vat,
		"tong_thanh_toan": tong_gia_tri_thuc_te,
		"so_luot_dat": so_luot,
		"tien_da_coc": tien_da_coc,
		"tien_can_thanh_toan": tien_can_thanh_toan,
		"cong_thanh_toan_truoc": cong_thanh_toan_truoc
	}


@app.route("/api/them_mon", methods=["POST"])
@login_required
def api_them_mon():
	try:
		data = request.json
		dat_phong_id = data.get("dat_phong_id")
		mon_an_id = data.get("mon_an_id")
		so_luong = int(data.get("so_luong", 1))
		dp = DatPhong.query.get(dat_phong_id)
		if not dp or dp.trang_thai != TrangThaiDatPhong.Xac_Nhan:
			return jsonify({"ok": False, "msg": "Đơn phòng không hợp lệ"}), 400
		existing_item = MonAnPhong.query.filter_by(ma_dat_phong=dat_phong_id,
												   ma_mon=mon_an_id).first()
		if existing_item:
			existing_item.so_luong += so_luong
		else:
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

		# 1. Tính toán lại bill lần cuối
		bill_data = tinh_toan_hoa_don(dp)

		# 2. Chốt giờ kết thúc (Quan trọng để tính tiền giờ chính xác lần cuối)
		dp.thoi_gian_ket_thuc = datetime.now()

		# 3. Xử lý Doanh Thu & Hóa Đơn
		# Lấy các chỉ số tiền từ kết quả tính toán
		tong_tien_thuc_te = bill_data["tong_thanh_toan"]  # Tiền khách dùng thực tế
		tien_da_coc = bill_data.get("tien_da_coc", 0)  # Tiền khách đã trả online

		# LOGIC: Doanh thu ghi nhận = Số lớn nhất (Không hoàn tiền thừa)
		# Nếu khách dùng 140k nhưng cọc 600k -> Doanh thu là 600k.
		# Nếu khách dùng 700k nhưng cọc 600k -> Doanh thu là 700k.
		doanh_thu_chot = max(tong_tien_thuc_te, tien_da_coc)

		# Kiểm tra xem đơn này đã có hóa đơn (do thanh toán online) chưa
		hoa_don = HoaDon.query.filter_by(ma_dat_phong=dp.id).first()

		if hoa_don:
			# === TRƯỜNG HỢP A: ĐÃ CÓ HÓA ĐƠN ONLINE ===
			# Cập nhật lại các thông tin chi tiết (do có thể gọi thêm món ăn)
			hoa_don.ma_nv = current_user.id
			hoa_don.thoi_gian_lap = datetime.now()
			hoa_don.tong_tien = bill_data["tong_tam_tinh"]
			hoa_don.giam_gia = bill_data["giam_gia"]
			hoa_don.vat = bill_data["vat"]
			hoa_don.tong_thanh_toan = doanh_thu_chot  # Lưu doanh thu chốt
			hoa_don.da_thanh_toan = True

			# Note thêm phương thức thanh toán nếu khách phải trả thêm tiền mặt
			if tong_tien_thuc_te > tien_da_coc:
				if hoa_don.cong_thanh_toan and 'Cash' not in hoa_don.cong_thanh_toan:
					hoa_don.cong_thanh_toan = f"{hoa_don.cong_thanh_toan} + Cash"
		else:
			# === TRƯỜNG HỢP B: CHƯA CÓ HÓA ĐƠN (Khách trả sau toàn bộ) ===
			hoa_don = HoaDon(
				ma_dat_phong=dp.id,
				ma_nv=current_user.id,
				thoi_gian_lap=datetime.now(),
				tong_tien=bill_data["tong_tam_tinh"],
				giam_gia=bill_data["giam_gia"],
				vat=bill_data["vat"],
				tong_thanh_toan=doanh_thu_chot,
				cong_thanh_toan='cash',  # Mặc định trả tiền mặt tại quầy
				da_thanh_toan=True
			)
			db.session.add(hoa_don)
			db.session.flush()  # Để sinh ID cho bước lưu lịch sử thẻ

		# 4. Lưu lịch sử thẻ (Nếu có giảm giá) - Yêu cầu 5
		if bill_data["giam_gia"] > 0:
			the = dp.khachhang.the_thanh_vien
			if the:
				# Kiểm tra xem đã lưu lịch sử cho hóa đơn này chưa để tránh lưu đè
				ls_exist = LichSuDungThe.query.filter_by(hoa_don_id=hoa_don.id).first()
				if not ls_exist:
					ls = LichSuDungThe(
						ma_the=the.id,
						hoa_don_id=hoa_don.id,
						ngay_su_dung=datetime.now(),
						so_tien_giam=bill_data["giam_gia"]
					)
					db.session.add(ls)

		# 5. Cập nhật trạng thái Đơn & Phòng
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

admin.add_view(PhongHatAdmin(PhongHat, db.session, name="Phòng hát"))
admin.add_view(KhachHangAdmin(KhachHang, db.session, name="Khách hàng"))
admin.add_view(NhanVienAdmin(NhanVien, db.session, name="Nhân viên"))
admin.add_view(MonAnAdmin(MonAn, db.session, name="Món ăn"))
admin.add_view(HoaDonAdmin(HoaDon, db.session, name="Hóa đơn"))

if __name__ == "__main__":
	app.run(debug=True)
