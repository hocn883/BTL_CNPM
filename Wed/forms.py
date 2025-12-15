from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Length, Email, Regexp


class LoginForm(FlaskForm):
	username = StringField(
		"Tài Khoản",
		validators=[
			DataRequired(message="Vui lòng nhập tài khoản"),
			Length(min=3, message="Tài khoản tối thiểu 3 ký tự")
		]
	)

	password = PasswordField(
		"Mật Khẩu",
		validators=[
			DataRequired(message="Vui lòng nhập mật khẩu"),
			Length(min=6, message="Mật khẩu tối thiểu 6 ký tự")
		]
	)


class RegisterForm(FlaskForm):
	name = StringField(
		"Họ và Tên",
		validators=[
			DataRequired(message="Vui lòng nhập họ và tên"),
			Length(min=3, message="Họ tên tối thiểu 3 ký tự")
		]
	)

	email = StringField(
		"Email",
		validators=[
			DataRequired(message="Vui lòng nhập email"),
			Email(message="Email không hợp lệ")
		]
	)

	phone = StringField(
		"Số điện thoại",
		validators=[
			DataRequired(message="Vui lòng nhập số điện thoại"),
			Regexp(
				r'^\+?\d{9,15}$',
				message="Số điện thoại không hợp lệ"
			)
		]
	)

	username = StringField(
		"Tên Tài Khoản",
		validators=[
			DataRequired(message="Vui lòng nhập tên tài khoản"),
			Length(min=4, message="Tên tài khoản tối thiểu 4 ký tự")
		]
	)

	password = PasswordField(
		"Mật Khẩu",
		validators=[
			DataRequired(message="Vui lòng nhập mật khẩu"),
			Length(min=6, message="Mật khẩu tối thiểu 6 ký tự")
		]
	)
