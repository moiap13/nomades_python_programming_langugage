from wtforms import Form
from wtforms.fields import StringField, EmailField, FileField
from wtforms.validators import DataRequired, Length, Email

from .custom_validators import validate_image_type


class UpdateUserForm(Form):
    # Same fields / validators as RegisterForm, minus the password fields:
    # the user is already authenticated and keeps their current password.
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
