from wtforms import Form
from wtforms.fields import StringField, TextAreaField
from wtforms.validators import DataRequired, Length


class CreatePostForm(Form):
    title = StringField(
        "Post Title",
        validators=[DataRequired(), Length(min=3)],
        render_kw={"placeholder": "Enter post title"},
    )
    content = TextAreaField(
        "Post Content",
        validators=[DataRequired(), Length(min=3)],
        render_kw={"placeholder": "Enter post content", "rows": 5},
    )
