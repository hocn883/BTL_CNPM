from flask import redirect, url_for
from flask_admin import BaseView, expose, AdminIndexView
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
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


class DashboardView(AdminIndexView):

	@expose("/")
	def index(self):
		# if not current_user.is_authenticated or current_user.userrole != Role.ADMIN:
		# 	return self.render("admin/403.html")

		total_booking = dao.count_DatPhong_XacNhan()
		total_revenue = dao.tong_doanh_thu()

		return self.render(
			"admin/dashboard.html",
			total_booking=total_booking,
			total_revenue=total_revenue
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
	column_list = ("ten_mon", "gia_niem_yet", "so_luong")
