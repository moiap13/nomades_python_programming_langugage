from wtforms import Form
from wtforms.fields import StringField, EmailField, PasswordField, FileField
from wtforms.validators import DataRequired, Length, Email, EqualTo


class RegisterForm(Form):
    firstname = StringField(
        "Firstname",
        validators=[DataRequired(), Length(min=3)],
        render_kw={"placeholder": "Firstname"},
    )
    lastname = StringField(
        "Lastname",
        validators=[DataRequired(), Length(min=3)],
        render_kw={"placeholder": "Lastname"},
    )
    uid = StringField(
        "Username",
        validators=[DataRequired(), Length(min=5, max=20)],
        render_kw={"placeholder": "Username"},
    )
    email = EmailField(
        "Email",
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "Email"},
    )
    pp = FileField(
        "Profile Picture",
        render_kw={"accept": "image/png, image/jpeg, image/jpg"},
    )
    pwd = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8)],
        render_kw={"placeholder": "Password"},
    )
    pwd2 = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("pwd", message="Passwords must match")],
        render_kw={"placeholder": "Confirm Password"},
    )


class LoginForm:
    pass
