from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField,EmailField, FloatField
from wtforms import BooleanField, SubmitField, RadioField, IntegerField
from wtforms import DecimalField, SubmitField, DateField, PasswordField
from wtforms.validators import InputRequired, NumberRange, EqualTo, Length, Optional
from wtforms import SelectField, SubmitField


class RegistrationForm(FlaskForm):
    user_id = StringField("User id:", validators=[InputRequired()])
    first_name=StringField("First Name:",validators=[InputRequired()])
    last_name=StringField("Last Name:",validators=[InputRequired()])
    dob = DateField("Date of Birth", validators=[InputRequired()])
    email=EmailField("Email Address",validators=[InputRequired()])
    password = PasswordField("Password:", validators=[InputRequired(),Length(min=8)])
    password2 = PasswordField("Confirm Password:", validators=[InputRequired(), EqualTo("password")])
    
    submit = SubmitField("Submit")
    
class LoginForm(FlaskForm):
    user_id=StringField("User id:",validators=[InputRequired()])
    password =PasswordField("Password",validators=[InputRequired(),])
    submit=SubmitField("Submit")
    
class DepositForm(FlaskForm):
    deposit=FloatField("How much money do you want to deposit into your betting account",validators=[InputRequired(),NumberRange(0.1,10000)])
    cardNum=DecimalField("Card Number",validators=[InputRequired()])
    cardName=StringField("Cardholders Full Name",validators=[InputRequired()])
    expiryDate=DateField("Expiry Date",validators=[InputRequired()])
    securityCode=DecimalField("Security Code",validators=[InputRequired()])
    submit = SubmitField("Submit")
    
class WithdrawForm(FlaskForm):
    withdraw=FloatField("How much money do you want to withdraw from your betting account",validators=[InputRequired(),NumberRange(100,10000)])
    cardNum=DecimalField("Card Number",validators=[InputRequired()])
    cardName=StringField("Cardholders Full Name",validators=[InputRequired()])
    expiryDate=DateField("Expiry Date",validators=[InputRequired()])
    securityCode=DecimalField("Security Code",validators=[InputRequired()])
    submit = SubmitField("Submit")
    
class RouletteForm(FlaskForm):
    colour = RadioField("Colour:", choices=["Red", "Black", "Green"], validators=[Optional()])
    number = IntegerField("Number:", validators=[Optional(), NumberRange(0, 36)])
    evenOrOdd = RadioField("Even or Odd:", choices=["Even", "Odd"], validators=[Optional()])
    bet = FloatField("Bet:", validators=[InputRequired(), NumberRange(0.5, 100000)])
    submit = SubmitField("Submit")
    
class RpsForm(FlaskForm):
    weapon=RadioField("Weapon:", choices=["Rock","Paper","Scissors"],validators=[InputRequired()])
    bet = FloatField("Bet:", validators=[InputRequired(), NumberRange(0.5, 100000)])
    submit= SubmitField("Submit")
    
class DailyLottoForm(FlaskForm):
    number1 = IntegerField("Number 1:", validators=[InputRequired(), NumberRange(1, 46)])
    number2 = IntegerField("Number 2:", validators=[InputRequired(), NumberRange(1, 46)])
    number3 = IntegerField("Number 3:", validators=[InputRequired(), NumberRange(1, 46)])
    number4 = IntegerField("Number 4:", validators=[InputRequired(), NumberRange(1, 46)])
    number5 = IntegerField("Number 5:", validators=[InputRequired(), NumberRange(1, 46)])
    number6 = IntegerField("Number 6:", validators=[InputRequired(), NumberRange(1, 46)])
    
    submit=SubmitField("Submit")