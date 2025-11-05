from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from flask_login import current_user
from flaskblog.models import User


class RegistrationForm(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    password = PasswordField('Passwort', validators=[DataRequired(), Length(min=8, max=25)])
    confirm_password = PasswordField('Bestätige das Passwort',
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Fertig!')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Dieser Username ist bereits vergeben. Wähle einen neuen.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Diese Email ist bereits in Benutzung. Wähle eine neue oder beantrage ein neues Passwort.')


class LoginForm(FlaskForm):
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    password = PasswordField('Passwort', validators=[DataRequired()])
    remember = BooleanField('Daten speichern')
    submit = SubmitField('Login')


class UpdateAccountForm(FlaskForm):
    username = StringField('Username',
                           validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    
    picture = FileField('Update dein Profilbild', validators=[FileAllowed(['jpg', 'png'])])
    submit = SubmitField('Update')

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('Dieser Username ist bereits vergeben. Wähle einen neuen.')

    def validate_email(self, email):
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Diese Email ist bereits in Benutzung. Wähle eine neue oder beantrage ein neues Passwort.')



class RequestResetForm(FlaskForm):
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    submit = SubmitField('Passwort zurücksetzen')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is None:
            raise ValidationError('Es gibt keinen Account der auf dieser Email registriert ist. Du musst Dich erst registrieren')


class ResetPasswordForm(FlaskForm):
    password = PasswordField('Passwort', validators=[DataRequired()])
    confirm_password = PasswordField('Passwort bestätigen',
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Passwort zurücksetzten')



class NewSubscriptionForm(FlaskForm):
    tier_level = SelectField(u'Your Choice', choices=[('G', 'Gold'), ('D', 'Diamond')])
    sub_length = SelectField(u'For how long?', choices=[('1', 'one month'), ('3', 'three months'), ('6', 'six months'), ('12', 'twelve months')])
    #password = PasswordField('Confirm with Password', validators=[DataRequired()])
    submit = SubmitField('Buy tier')