from flask import Flask, render_template, request, redirect, url_for, flash, session
from fx_api import get_fx_rates, get_fx_news
from paypal_api import (
    login_user,
    handle_callback,
    get_user_balance,
    process_payment,
    capture_order
)

app = Flask(__name__)
app.secret_key = "supersecretkey"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login')
def login():
    try:
        return redirect(login_user())
    except Exception as e:
        flash(f"Login failed: {str(e)}")
        return redirect(url_for('home'))

@app.route('/callback')
def callback():
    try:
        user_info = handle_callback()
        full_name = f"{user_info.get('given_name', '')} {user_info.get('family_name', '')}".strip() or user_info.get('name', '') or user_info.get("email", "Guest")

        session['user_name'] = full_name
        session['user_email'] = user_info.get("email", "Guest")
        return redirect(url_for('dashboard'))
    except Exception as e:
        flash(f"Callback error: {str(e)}")
        return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    user_name = session.get('user_name', 'Guest')
    user_email = session.get('user_email', 'Guest')

    try:
        fx_rates = get_fx_rates()  # dict like {"USD": 0.74, "EUR": 0.68, ...}
        currency_list = sorted(fx_rates.keys())  # All currencies returned by API
    except Exception as e:
        flash(f"FX API error: {str(e)}")
        fx_rates = {}
        currency_list = []

    try:
        balance_data = get_user_balance()
        balance = balance_data.get("value", "0.00")
        currency = balance_data.get("currency_code", "USD")
    except Exception as e:
        flash(f"PayPal data error: {str(e)}")
        balance = "0.00"
        currency = "USD"

    return render_template(
        'services.html',
        user=user_name,
        email=user_email,
        balance=balance,
        currency=currency,
        rates=fx_rates,
        currency_list=currency_list
    )

@app.route('/buy', methods=['POST'])
def buy():
    selected_currency = request.form.get('currency')  # e.g. "JPY" or "GBP"
    foreign_amount = request.form.get('amount')       # amount of foreign currency user wants
    email = request.form.get('email')

    if not all([selected_currency, foreign_amount, email]):
        flash("All fields are required.")
        return redirect(url_for('dashboard'))

    try:
        foreign_amount = float(foreign_amount)
        if foreign_amount <= 0:
            flash("Amount must be positive.")
            return redirect(url_for('dashboard'))
    except ValueError:
        flash("Invalid amount.")
        return redirect(url_for('dashboard'))

    try:
        fx_rates = get_fx_rates()  # e.g. {"JPY": 140.0, "GBP": 0.82, ...}
        rate = fx_rates.get(selected_currency)
        if not rate:
            flash(f"Currency {selected_currency} is not supported.")
            return redirect(url_for('dashboard'))

        # Convert foreign amount to USD (assuming your fx_rates are foreign units per 1 USD)
        # So: USD_amount = foreign_amount / rate
        usd_amount = foreign_amount / rate
        usd_amount = round(usd_amount, 2)

        approval_url, order_id = process_payment(email, usd_amount, "USD")
        if approval_url:
            # Save order details in session for later reference
            session['order_id'] = order_id
            session['foreign_currency'] = selected_currency
            session['foreign_amount'] = foreign_amount
            session['usd_amount'] = usd_amount
            return redirect(approval_url)
        else:
            flash("Failed to create PayPal order.")
            return redirect(url_for('dashboard'))

    except Exception as e:
        flash(f"Payment error: {str(e)}")
        return redirect(url_for('dashboard'))

@app.route('/capture_payment')
def capture_payment():
    order_id = request.args.get('token') or session.get('order_id')
    if not order_id:
        flash("Missing order ID")
        return redirect(url_for('dashboard'))

    try:
        payment_info = capture_order(order_id)
        if payment_info and payment_info.get("status") == "COMPLETED":
            # Fetch stored foreign currency info
            foreign_currency = session.get('foreign_currency', 'N/A')
            foreign_amount = session.get('foreign_amount', 'N/A')
            usd_amount = session.get('usd_amount', 'N/A')

            return render_template(
                'order_result.html',
                fOrderID=payment_info.get("order_id"),
                fStatus=payment_info.get("status"),
                fAmount=usd_amount,
                fCurrency="USD",
                fForeignAmount=foreign_amount,
                fForeignCurrency=foreign_currency,
                fName=payment_info.get("payer_name"),
                fSurname=payment_info.get("payer_surname"),
                fEmail=payment_info.get("payer_email"),
                fPayPalID=payment_info.get("payer_id")
            )
        else:
            flash("Payment capture failed or incomplete.")
            return redirect(url_for('dashboard'))
    except Exception as e:
        flash(f"Error capturing payment: {str(e)}")
        return redirect(url_for('dashboard'))

@app.route('/fx-news')
def fx_news():
    try:
        news_items = get_fx_news()
    except Exception as e:
        news_items = [{"title": f"Error fetching news: {str(e)}", "url": "#", "published_utc": "", "description": ""}]
    return render_template('fx_news.html', news=news_items)

@app.route('/fx-chart')
def fx_chart():
    try:
        rates = get_fx_rates()
        fx_symbols = {cur: f"C:{cur}SGD" for cur in rates.keys()}
    except Exception:
        fx_symbols = {}

    return render_template('fx_chart.html', fx_symbols=fx_symbols)

@app.route('/logout')
def logout():
    # Clear session data
    session.clear()
    # Redirect to login or home
    return redirect(url_for('login')) 

if __name__ == '__main__':
    app.run(debug=True) 