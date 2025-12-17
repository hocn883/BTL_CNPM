<<<<<<< HEAD
from flask import render_template, Flask, request, redirect,url_for,flash
from Models import PhongHat ,User,KhachHang,NhanVien
from _init_ import app , login
import dao
from flask_login import login_user, current_user, login_manager, logout_user
import hashlib
@app.route("/",methods=["GET","POST"])
def index():
    cate=dao.load_Loaiphong()
    phongs=dao.load_phong()
    return render_template("index.html", cate=cate,phong=phongs)
@app.route("/Login", methods=["GET", "POST"])
def Login():
    err_msg = None
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user1 = dao.check_login(username, hashlib.sha256(password.encode("utf-8")).hexdigest())
        if user1:
            login_user(user1)
            return redirect(url_for("index"))
        else:
            err_msg = "Sai tài khoản hoặc mật khẩu!"

    return render_template("login.html", err_msg=err_msg)
@app.route("/create" ,methods=["GET","POST"])
def create():
    err_msg = None
    if request.method == "POST":
        data=request.form
        password=request.form.get("password")
        confirm=request.form.get("confirm")
        if password != confirm:
            err_msg="Mật khẩu xác nhận không chính xác!"
            return render_template("create.html", err_msg=err_msg)
        u= dao.add_KH(data.get("name"), data.get("sdt"), data.get("email"), data.get("username"), data.get("password"))
        if(u):
            err_msg="Thông Tin đăng nhập đã được sử dụng"
            return render_template("create.html", err_msg=err_msg)
        if data.get("password")==None or data.get("confirm")==None or data.get("username")==None or data.get("email")==None or data.get("name")==None or data.get("confirm")==None:
            err_msg="Vui Lòng điền đầy đủ thông tin!"
            return render_template("create.html", err_msg=err_msg)
        err_msg="Đăng Ký Thành Công!"
    return render_template("create.html", err_msg=err_msg)
@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("index"))
@app.route("/product")
def phonghat():
    return render_template("phonghat.html")
@app.route("/datphong/<int:id>",methods=["GET","POST"])
def datphong(id):
    if not current_user.is_authenticated:
        return redirect(url_for("Login"))

    phong = dao.get_phong_by_id(id)

    if request.method == "POST":
        hours = int(request.form.get("hours", 1))
        date = request.form.get("date")
        time_slot = request.form.get("time_slot")
        return redirect(url_for("step02", id=id, hours=hours, date=date, time_slot=time_slot))
    return render_template("phonghat.html", p=phong)
@app.route("/step02",methods=["GET","POST"])
def step02():
    id=request.args.get("id")
    phong = dao.get_phong_by_id(id)
    hours = request.args.get("hours", type=int)
    date = request.args.get("date")
    time_slot = request.args.get("time_slot")
    if request.method == "POST":
        return redirect(url_for("step03",id=id, phong=phong, hours=hours, date=date, time_slot=time_slot))
    return render_template("step2.html", p=phong, hours=hours, date=date, time_slot=time_slot)
@app.route("/step03",methods=["GET","POST"])
def step03():
    id=request.args.get("id")
    phong=dao.get_phong_by_id(id)
    hours = request.args.get("hours", type=int)
    date = request.args.get("date")
    time_slot = request.args.get("time_slot")
    return render_template("step3.html", p=phong, hours=hours, date=date, time_slot=time_slot)
@app.route("/khachhang")
=======
from flask import render_template, request, redirect, url_for

import dao
from Wed.forms import RegisterForm
from _init_ import app
from forms import LoginForm


@app.route("/", methods=["GET", "POST"])
def index():
	cate = dao.load_Loaiphong()
	username = request.form.get("username")
	print(username)
	return render_template("index.html", cate=cate)


@app.route("/login", methods=["GET", "POST"])
def login():
	form = LoginForm()

	if form.validate_on_submit():
		username = form.username.data
		password = form.password.data

		print(username, password)

		return redirect(url_for("login"))

	return render_template("login.html", form=form)


@app.route("/create", methods=["GET", "POST"])
def logout():
	form = RegisterForm()

	if form.validate_on_submit():
		print(
			form.name.data,
			form.email.data,
			form.phone.data,
			form.username.data
		)
		return redirect("/login")

	return render_template("create.html", form=form)


@app.route("/product")
def phonghat():
	return render_template("phonghat.html")


@app.route("/step02")
def step02():
	return render_template("step2.html")


@app.route("/step3")
def step03():
	return render_template("step3.html")


@app.route("/home")
>>>>>>> origin/main
def home():
	return render_template("Home.html")


@app.route("/nhanvien")
def nhanvien():
<<<<<<< HEAD
    return render_template("nhanvien.html")
@login.user_loader
def load_user(id):
        u = KhachHang.query.get(int(id))
        if u:
            return u
        return NhanVien.query.get(int(id))
if(__name__ == "__main__"):
    app.run(debug=True)
=======
	return render_template("nhanvien.html")


if (__name__ == "__main__"):
	app.run(debug=True)
>>>>>>> origin/main
