from wtforms import Form
from wtforms.fields import StringField, EmailField, PasswordField, FileField
from wtforms.validators import DataRequired, Length, Email, EqualTo, Optional

from .custom_validators import validate_password, validate_image_type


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
        validators=[validate_image_type],
        render_kw={"accept": "image/png, image/jpeg, image/jpg"},
    )
    pwd = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8), validate_password],
        render_kw={"placeholder": "Password"},
    )
    pwd2 = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("pwd", message="Passwords must match")],
        render_kw={"placeholder": "Confirm Password"},
    )


class LoginForm:
    # TODO: create login formular
    pass
