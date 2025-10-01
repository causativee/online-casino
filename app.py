from flask import Flask, render_template, request, make_response, session, redirect, url_for, g
from random import randint
from datetime import datetime
from random import choice
from forms import RegistrationForm, LoginForm, DepositForm, WithdrawForm, RouletteForm, RpsForm, DailyLottoForm
from database import get_db, close_db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_session import Session
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"]="1234"     #protect form CSRF attack
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

#Luhn algorithm to verify credit card numbers
def luhn_algorithm(card_number):
    card_number = str(card_number)
    # Reverse the card number
    reversed_card_number = card_number[::-1]
    total = 0
    for i in range(len(reversed_card_number)):
        digit = int(reversed_card_number[i])
        if i % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0

@app.before_request
def load_logged_in_user():
    g.user = session.get("user_id",None)        #g means global, global variable

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if g.user is None:
            return redirect(url_for("login",next=request.url))
        return view(*args,**kwargs)

    return wrapped_view

#welcome screen with login and register button ("/")
@app.route("/")
def welcome():
    return render_template("welcome.html")

#home page after user logs in
@app.route("/home")
@login_required
def home():
    db =get_db()
    balance=db.execute("""SELECT amount FROM balance WHERE user_id=?;""",(g.user,)).fetchone()
    name=db.execute("""SELECT user_id FROM users WHERE user_id=?""",(g.user,)).fetchone()
    return render_template("home.html",balance=balance, name=name)

@app.route("/register",methods=["GET","POST"])
def register():
    form=RegistrationForm()
    message=""
    if form.validate_on_submit():
        user_id = form.user_id.data
        email=form.email.data
        dob=form.dob.data
        first_name=form.first_name.data
        last_name=form.last_name.data
        password = form.password.data
        password2 = form.password2.data
        
        db=get_db()
        conflict_user=db.execute("""SELECT * FROM users WHERE user_id =?;""",(user_id,)).fetchone()
        if conflict_user is not None:
            form.user_id.errors.append("Username is already taken")
        else:
            db.execute("""INSERT INTO users (user_id,first_name,last_name,dob,email,password) VALUES (?,?,?,?,?,?);""",(user_id,first_name,last_name,dob,email,generate_password_hash(password)))
            db.commit()
            
            db.execute("""INSERT INTO balance (user_id, amount) VALUES (?, ?);""", (user_id, 0))    #setting the users bank balance to 0
            db.commit()
            
            message="U have successfully opened an account"
        
    return render_template("register.html", form=form,message=message)

@app.route("/login",methods=["GET","POST"])
def login():
    form=LoginForm()
    if form.validate_on_submit():
        user_id=form.user_id.data
        password=form.password.data
        db=get_db()
        conflict_user=db.execute("""SELECT * FROM users WHERE user_id =?;""",(user_id,)).fetchone()
        if conflict_user is None:
            form.user_id.errors.append("No such username")
        elif not check_password_hash(conflict_user["password"],password):
            form.password.errors.append("Incorrect password")
        else:
            session.clear()
            session["user_id"]=user_id
            next_page=request.args.get("next")
            if not next_page:
                next_page=url_for("home")
            return redirect(next_page)
    return render_template("login.html",form=form)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("welcome"))

@app.route("/account_details")
@login_required
def account_details():
    db=get_db()
    account=db.execute(""" SELECT * FROM users WHERE user_id =?;
                    """,(g.user,)).fetchone()
    balance=db.execute("""SELECT amount FROM balance WHERE user_id=?;""",(g.user,)).fetchone()
    return render_template("account_details.html",account=account, balance=balance)


@app.route("/deposit",methods=["GET","POST"])
@login_required
def deposit ():
    form=DepositForm()
    message=""
    if form.validate_on_submit():
        deposit=form.deposit.data
        cardNum=form.cardNum.data
        cardName=form.cardName.data
        expiryDate=form.expiryDate.data
        securityCode=form.securityCode.data
        
        db=get_db()

        if luhn_algorithm(cardNum):
            message=f"U have Successfully deposited {deposit} into your account"
            balance=db.execute("""SELECT amount FROM balance WHERE user_id=?;""",(g.user,)).fetchone()['amount']
            finalBalance = balance + deposit
            db.execute(""" UPDATE balance SET amount = ? WHERE user_id=?;""",(finalBalance,g.user))
            db.commit()
        else:
            message="Invalid Credit Card number, try again"
            
    return render_template("deposit.html",form=form,message=message)


@app.route("/withdraw",methods=["GET","POST"])
@login_required
def withdraw():
    form=WithdrawForm()
    message=""
    if form.validate_on_submit():
        withdraw=form.withdraw.data
        cardNum=form.cardNum.data
        cardName=form.cardName.data
        expiryDate=form.expiryDate.data
        securityCode=form.securityCode.data
        
        db=get_db()

        if luhn_algorithm(cardNum):
            balance=db.execute("""SELECT amount FROM balance WHERE user_id=?;""",(g.user,)).fetchone()['amount']
            if withdraw > balance:
                message="Insufficient funds to withdraw"
            else:
                finalBalance = balance - withdraw
                db.execute(""" UPDATE balance SET amount = ? WHERE user_id=?;""",(finalBalance,g.user))
                db.commit()
                message=f"U have Successfully withdrew {withdraw} from your betting account back to your card"
        else:
            message="Invalid Credit Card number, try again"
            
    return render_template("withdraw.html",form=form,message=message)

@app.route("/roulette", methods=["GET", "POST"])
@login_required
def roulette():
    form = RouletteForm()
    message = ""
    db = get_db()
    currentBalance = db.execute("SELECT amount FROM balance WHERE user_id=?", (g.user,)).fetchone()[0]

    roulette_wheel = {
        0: 'Green', 1: 'Red', 2: 'Black', 3: 'Red', 4: 'Black', 5: 'Red', 6: 'Black', 7: 'Red',
        8: 'Black', 9: 'Red', 10: 'Black', 11: 'Black', 12: 'Red', 13: 'Black',
        14: 'Red', 15: 'Black', 16: 'Red', 17: 'Black', 18: 'Red', 19: 'Red',
        20: 'Black', 21: 'Red', 22: 'Black', 23: 'Red', 24: 'Black', 25: 'Red',
        26: 'Black', 27: 'Red', 28: 'Black', 29: 'Black', 30: 'Red', 31: 'Black',
        32: 'Red', 33: 'Black', 34: 'Red', 35: 'Black', 36: 'Red'
    }

    randomNumber = randint(0, 36)
    colourResult = roulette_wheel[randomNumber]

    
    if form.validate_on_submit():
        colour = form.colour.data  
        number = form.number.data
        evenOrOdd = form.evenOrOdd.data
        bet = form.bet.data

        if bet > currentBalance:
            message="Insufficient funds to Bet"
        else:
            
            if not (colour or number or evenOrOdd):
                message = "Can't bet without any entries"
            elif not bet:
                message = "No bet amount entered"
            else:
                winnings = 0
               
                if colour == colourResult:
                    winnings += bet * 2  # 2 to 1 payout
                
                if number == randomNumber:
                    winnings += bet * 36  # 36 to 1 payout
                
                if evenOrOdd == 'Even' and randomNumber % 2 == 0:
                    winnings += bet * 2  # 2 to 1 payout
                    
                elif evenOrOdd == 'Odd' and randomNumber % 2 != 0:
                    winnings += bet * 2  # 2 to 1 payout

                if winnings > 0:
                    currentBalance += winnings
                    message = f"You won {winnings}!"
                else:
                    currentBalance -= bet
                    message = "You lost"

                db.execute("UPDATE balance SET amount=? WHERE user_id=?", (currentBalance, g.user))
                db.commit()
                

    return render_template("roulette.html", form=form, message=message, currentBalance=currentBalance, randomNumber=randomNumber)


@app.route("/rps", methods=["GET", "POST"])
@login_required
def rps():
    form=RpsForm()
    message=""
    db = get_db()
    currentBalance = db.execute("SELECT amount FROM balance WHERE user_id=?", (g.user,)).fetchone()[0]
    if form.validate_on_submit():
        bet=form.bet.data
        weapon=form.weapon.data
        
        if bet > currentBalance:
            message="Insufficient funds to Bet"
        else:
            #wins are 2/1 payout, draws are breakeven, losses are losses
            n =randint(1,3)
            game_dict={1:"Rock", 2:"Paper", 3:"Scissors"}
            if weapon == game_dict[n]:
                message="Draw, You broke even"
            elif weapon != game_dict[n]:
                winnings = 0
                if n==1 and weapon =="Scissors":
                    currentBalance -= bet
                    message=f"You Lost, Computer picked {game_dict[n]}"
                elif n==2 and weapon =="Rock":
                    currentBalance -= bet
                    message=f"You Lost, Computer picked {game_dict[n]}"
                elif n==3 and weapon =="Paper":
                    currentBalance -= bet
                    message=f"You Lost, Computer picked {game_dict[n]}"
                elif n==1 and weapon =="Paper":
                    currentBalance += bet * 2
                    winnings = bet* 2
                    message=f"You won £{winnings}, Computer picked {game_dict[n]}"
                elif n==2 and weapon =="Scissors":
                    currentBalance += bet * 2 
                    winnings = bet* 2
                    message=f"You won £{winnings}, Computer picked {game_dict[n]}"
                elif n==3 and weapon =="Rock":
                    currentBalance += bet * 2 
                    winnings = bet* 2
                    message=f"You won £{winnings}, Computer picked {game_dict[n]}"
                    
            db.execute("UPDATE balance SET amount=? WHERE user_id=?", (currentBalance, g.user))
            db.commit()
                    

    return render_template("rps.html", form=form, message=message, currentBalance=currentBalance)

@app.route("/dailylotto",methods=["GET", "POST"])
@login_required
def dailylotto():
    message=""
    playerNumbers=[]
    generatedNumbers=[]
    db = get_db()
    currentBalance = db.execute("SELECT amount FROM balance WHERE user_id=?", (g.user,)).fetchone()[0]
    
    
    form=DailyLottoForm()
    if form.validate_on_submit():
        if request.cookies.get("voted") == "yes":
            return render_template("dailylotto.html",form=form, message="Youve already played today, come back again tomorrow",currentBalance=currentBalance)
    
        winnings=1
        number1=form.number1.data
        number2=form.number2.data
        number3=form.number3.data
        number4=form.number4.data
        number5=form.number5.data
        number6=form.number6.data
        
        playerNumbers.append(number1)
        playerNumbers.append(number2)
        playerNumbers.append(number3)
        playerNumbers.append(number4)
        playerNumbers.append(number5)
        playerNumbers.append(number6)
        
        n=randint(1,46)
        for i in range(6):
            generatedNumbers.append(n)
        
        for i in range(len(playerNumbers)):
            if playerNumbers in generatedNumbers:
                winnings*=10
            
                
        currentBalance+=winnings
        
        if winnings==0:
            message="Unlucky, Come back tomorrow"
        else:
            message=f"You won £{winnings}"
        
        db.execute("UPDATE balance SET amount=? WHERE user_id=?", (currentBalance, g.user))
        db.commit()   
        
        response=make_response(render_template("dailylotto.html",form=form,message=message, currentBalance=currentBalance))
        
        response.set_cookie("voted","yes",max_age=86400)
        return response

    return render_template("dailylotto.html",form=form,message=message,currentBalance=currentBalance)