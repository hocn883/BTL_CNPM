# from flask import Blueprint, render_template
# from flask_login import login_required, current_user
# from Wed.Models import Role, DatPhong, HoaDon
#
# admin_bp = Blueprint("admin_bp", __name__, url_prefix="/admin")
#
#
# @admin_bp.route("/dashboard")
# @login_required
# def dashboard():
# 	# if current_user.userrole != Role.ADMIN:
# 	# 	return "Forbidden", 403
#
# 	total_booking = DatPhong.query.count()
# 	total_revenue = sum(h.tong_thanh_toan for h in HoaDon.query.all())
#
# 	return render_template(
# 		"admin/dashboard.html",
# 		total_booking=total_booking,
# 		total_revenue=total_revenue
# 	)
