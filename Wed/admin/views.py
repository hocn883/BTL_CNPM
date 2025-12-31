from flask import redirect, url_for
from flask_admin import expose, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from markupsafe import Markup

from Wed import dao


class SecureModelView(ModelView):
	def is_accessible(self):
		return True

	# return (
	#     current_user.is_authenticated
	#     and hasattr(current_user, "userrole")
	#     and current_user.userrole == Role.ADMIN
	# )

	def inaccessible_callback(self, name, **kwargs):
		return redirect(url_for("login"))

	can_view_details = True


# Hàm định dạng tiền
def _format_money(view, context, model, name):
	value = getattr(model, name)
	if value is None:
		return ""
	return "{:,.0f} VNĐ".format(value)


class DashboardView(AdminIndexView):

	@expose("/")
	def index(self):
		# if not current_user.is_authenticated or current_user.userrole != Role.ADMIN:
		#  return self.render("admin/403.html")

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

		# --- PHẦN MỚI: Xử lý dữ liệu biểu đồ Cột (Loại phòng) ---
		stats_by_type = dao.thong_ke_doanh_thu_theo_loai_phong()

		type_labels = []
		type_data = []

		for item in stats_by_type:
			# item[0] là Enum (LoaiPhong.Vip), ta lấy .name để ra chữ "Vip"
			if item[0]:
				type_labels.append(item[0].name)
			else:
				type_labels.append("Khác")

			# item[1] là Decimal tiền, ép kiểu float
			type_data.append(float(item[1]) if item[1] else 0)

		return self.render(
			"admin/dashboard.html",
			total_booking=total_booking,
			total_revenue=total_revenue,
			week_revenue=week_revenue,
			stats_today=stats_today,
			chart_labels=chart_labels,
			chart_data=chart_data,
			type_labels=type_labels,
			type_data=type_data
		)


class PhongHatAdmin(SecureModelView):
	column_list = ("img", "ten_phong", "suc_chua", "trang_thai", "loai_phong", "gia_theo_gio")
	form_excluded_columns = ("dat_phongs",)
	column_filters = ['trang_thai', 'loai_phong']
	column_searchable_list = ['ten_phong']

	# --- THÊM LABEL TIẾNG VIỆT ---
	column_labels = {
		"img": "Hình ảnh",
		"ten_phong": "Tên phòng",
		"suc_chua": "Sức chứa",
		"trang_thai": "Trạng thái",
		"loai_phong": "Loại phòng",
		"gia_theo_gio": "Giá giờ"
	}

	# Hàm định dạng hiển thị ảnh
	def _list_thumbnail(view, context, model, name):
		if not model.img:
			return ""
		# Giả sử ảnh lưu trong static/img/
		return Markup(
			f'<img src="/static/img/{model.img}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 5px;">')

	# Gán hàm định dạng vào cột 'img'
	column_formatters = {
		'img': _list_thumbnail,
		'gia_theo_gio': _format_money
	}


class KhachHangAdmin(SecureModelView):
	column_list = ("username", "ten", "sdt", "email")
	column_searchable_list = ['ten', 'sdt', 'email', 'username']
	form_excluded_columns = ("dat_phongs", "the_thanh_vien")

	# --- THÊM LABEL TIẾNG VIỆT ---
	column_labels = {
		"username": "Tài khoản",
		"ten": "Tên khách hàng",
		"sdt": "Số điện thoại",
		"email": "Email"
	}


class NhanVienAdmin(SecureModelView):
	column_list = ("username", "ten_nv", "userrole")

	# --- THÊM LABEL TIẾNG VIỆT ---
	column_labels = {
		"username": "Tài khoản",
		"ten_nv": "Tên nhân viên",
		"userrole": "Vai trò"
	}


class MonAnAdmin(SecureModelView):
	column_list = ("ten_mon", "gia_niem_yet")

	# --- THÊM LABEL TIẾNG VIỆT ---
	column_labels = {
		"ten_mon": "Tên món",
		"gia_niem_yet": "Giá niêm yết"
	}

	column_formatters = {
		'gia_niem_yet': _format_money
	}


class HoaDonAdmin(SecureModelView):
	# Chọn các cột muốn hiện trong bảng
	column_list = ("id", "thoi_gian_lap", "tong_tien", "giam_gia", "vat", "tong_thanh_toan",
				   "nhanvien", "datphong.khachhang")
	column_filters = ['thoi_gian_lap', 'nhanvien.ten_nv']
	column_formatters = {
		'tong_tien': _format_money,
		'giam_gia': _format_money,
		'vat': _format_money,
		'tong_thanh_toan': _format_money
	}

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
