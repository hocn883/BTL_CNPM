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
def home():
	return render_template("Home.html")


@app.route("/nhanvien")
def nhanvien():
	return render_template("nhanvien.html")


if (__name__ == "__main__"):
	app.run(debug=True)
