from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, RadioField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, NumberRange, Length, Email
from flask_wtf.file import FileField, FileAllowed, FileRequired
from flask_pagedown.fields import PageDownField
from project import images


class AddMessageForm(FlaskForm):
    name = StringField("Your name ", validators=[DataRequired()])
    email = StringField(
        "Email", validators=[DataRequired(), Email(), Length(min=6, max=40)]
    )
    phone_number = StringField(
        "Your Phone Number", validators=[DataRequired()])
    body = TextAreaField(
        "Say something", validators=[DataRequired(), Length(min=1, max=340)]
    )
