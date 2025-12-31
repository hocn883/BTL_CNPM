from flask import redirect, url_for
from flask_admin import expose, AdminIndexView
from flask_admin.contrib.sqla import ModelView

from Wed import dao


class SecureModelView(ModelView):
	def is_accessible(self):
		return True

	# return (
	# 		current_user.is_authenticated
	# 		and hasattr(current_user, "userrole")
	# 		and current_user.userrole == Role.ADMIN
	# )

	def inaccessible_callback(self, name, **kwargs):
		return redirect(url_for("login"))

	can_view_details = True


class DashboardView(AdminIndexView):

	@expose("/")
	def index(self):
		# if not current_user.is_authenticated or current_user.userrole != Role.ADMIN:
		# 	return self.render("admin/403.html")

		# 1. Các số liệu tổng quan
		total_booking = dao.count_DatPhong_XacNhan()
		total_revenue = dao.tong_doanh_thu()
		week_revenue = dao.tong_doanh_thu_tuan()  # Mới

		# 2. Dữ liệu bảng: Doanh thu từng phòng hôm nay
		stats_today = dao.thong_ke_doanh_thu_phong_hom_nay()

		# 3. Dữ liệu biểu đồ: Xu hướng 7 ngày qua
		stats_7_days = dao.thong_ke_doanh_thu_7_ngay()

		# Xử lý dữ liệu cho ChartJS
		chart_labels = []
		chart_data = []

		from datetime import timedelta, datetime
		today = datetime.now().date()

		# --- BƯỚC 1: Đưa hết dữ liệu DB về dạng String "YYYY-MM-DD" ---
		data_map = {}
		for res in stats_7_days:
			# res[0] có thể là date hoặc string, ta ép hết về string để làm Key chuẩn
			date_key = str(res[0])
			revenue = float(res[1]) if res[1] else 0
			data_map[date_key] = revenue

		# --- BƯỚC 2: Tạo dữ liệu 7 ngày liên tục ---
		for i in range(6, -1, -1):
			day = today - timedelta(days=i)

			# Tạo Key chuẩn "YYYY-MM-DD" để tìm trong data_map
			key_str = day.strftime("%Y-%m-%d")

			# Tạo Label hiển thị (VD: 31/12)
			chart_labels.append(day.strftime("%d/%m"))

			# Tra cứu doanh thu bằng key_str
			# Nếu ngày đó không có trong data_map -> trả về 0
			chart_data.append(data_map.get(key_str, 0))

		return self.render(
			"admin/dashboard.html",
			total_booking=total_booking,
			total_revenue=total_revenue,
			week_revenue=week_revenue,
			stats_today=stats_today,
			chart_labels=chart_labels,
			chart_data=chart_data
		)


class PhongHatAdmin(SecureModelView):
	column_list = (
		"ten_phong",
		"suc_chua",
		"trang_thai",
		"loai_phong",
		"gia_theo_gio",
	)
	form_excluded_columns = ("dat_phongs",)


class KhachHangAdmin(SecureModelView):
	column_list = ("username", "ten", "sdt", "email")
	form_excluded_columns = ("dat_phongs", "the_thanh_vien")


class NhanVienAdmin(SecureModelView):
	column_list = ("username", "ten_nv", "userrole")


class MonAnAdmin(SecureModelView):
	column_list = ("ten_mon", "gia_niem_yet")


class HoaDonAdmin(SecureModelView):
	# Chọn các cột muốn hiện trong bảng
	column_list = ("id", "thoi_gian_lap", "tong_tien", "giam_gia", "vat", "tong_thanh_toan",
				   "nhanvien", "datphong.khachhang")

	column_labels = {
		"id": "Mã HĐ",
		"thoi_gian_lap": "Ngày lập",
		"tong_tien": "Tổng tiền",
		"giam_gia": "Giảm giá",
		"vat": "VAT",
		"tong_thanh_toan": "Thanh toán",
		"nhanvien": "Nhân viên",
		"datphong.khachhang": "Khách hàng"
	}

	# Cho phép export ra CSV/Excel nếu cần
	can_export = True

	# Sắp xếp mặc định theo ngày mới nhất
	column_default_sort = ('thoi_gian_lap', True)

	# Không cho sửa/xóa hóa đơn để bảo toàn dữ liệu (tùy chọn)
	can_edit = True
	can_delete = False
