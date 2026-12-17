from string import ascii_uppercase, ascii_lowercase, digits, punctuation

from wtforms import Field, Form, ValidationError

ACCEPTED_IMGS_TYPES: list[str] = ["image/jpg", "image/jpeg", "image/png"]


def validate_password(form: Form, field: Field) -> None:
    return
    if len(field.data) < 8:
        raise ValidationError("Password lenght should be greater than 8")
    if not any([c in ascii_uppercase for c in field.data]):
        raise ValidationError("Password should contain at least one upper case letter")
    if not any([c in ascii_lowercase for c in field.data]):
        raise ValidationError("Password should contain at least one lower case letter")
    if not any([c in digits for c in field.data]):
        raise ValidationError("Password should contain at least one digit")
    if not any([c in punctuation for c in field.data]):
        raise ValidationError("Password should contain at least one special char")


def validate_image_type(form: Form, field: Field) -> None:
    if field.data and field.data.content_type not in ACCEPTED_IMGS_TYPES:
        raise ValidationError(
            "Image type not supported, please provide either: png, jpg, jpeg"
        )
