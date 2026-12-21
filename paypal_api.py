from requests_oauthlib import OAuth2Session
from requests.auth import HTTPBasicAuth
from flask import session, request
import requests

# Sandbox credentials - replace with your real client ID and secret
client_id = "Af3GX9oc34TRwqgWHPyuchX7HZndBU5K37La076XSwwYD3NKXTOh-3G8O0FzTLWTaNHexzK0i7V5wonL"
client_secret = "EJMK0cgcQebKtZtizdyR1tuh7G4VNFqCSsDEv_kBKtvFw5yupw-gIHHneA1D0MnQTW1vFi2jyOUzW16N"

authorization_base_url = 'https://www.sandbox.paypal.com/signin/authorize'
token_url = 'https://api-m.sandbox.paypal.com/v1/oauth2/token'
redirect_uri = 'http://127.0.0.1:5000/callback'

def login_user():
    paypal = OAuth2Session(client_id, redirect_uri=redirect_uri, scope=[
        'openid', 'profile', 'email', 'address',
        'https://uri.paypal.com/services/paypalattributes'
    ])
    authorization_url, state = paypal.authorization_url(authorization_base_url)
    session['oauth_state'] = state
    return authorization_url

def handle_callback():
    paypal = OAuth2Session(client_id, state=session['oauth_state'], redirect_uri=redirect_uri)
    code = request.args.get('code')
    auth = HTTPBasicAuth(client_id, client_secret)
    token = paypal.fetch_token(token_url, code=code, auth=auth)
    session['oauth_token'] = token

    return get_user_profile()

def get_user_profile():
    token = session.get("oauth_token")
    if not token:
        raise Exception("Missing OAuth token")

    headers = {
        'Authorization': f"Bearer {token['access_token']}"
    }

    res = requests.get(
        "https://api-m.sandbox.paypal.com/v1/identity/openidconnect/userinfo?schema=openid",
        headers=headers
    )
    res.raise_for_status()
    return res.json()
def get_user_balance():
    token = session.get("oauth_token")
    if not token:
        raise Exception("Missing OAuth token")

    headers = {
        'Authorization': f"Bearer {token['access_token']}"
    }

    res = requests.get(
        "https://api-m.sandbox.paypal.com/v1/reporting/balances",
        headers=headers
    )
    res.raise_for_status()
    balances = res.json().get("balances", [])

    # Prefer USD
    for b in balances:
        if b.get("currency_code") == "USD":
            return b.get("total_balance", {"value": "0.00", "currency_code": "USD"})

    # Then try SGD
    for b in balances:
        if b.get("currency_code") == "SGD":
            return b.get("total_balance", {"value": "0.00", "currency_code": "SGD"})

    # Otherwise return first with non-zero balance
    for b in balances:
        amount = float(b.get("total_balance", {}).get("value", "0.00"))
        if amount > 0:
            return b.get("total_balance")

    # Fallback
    return balances[0].get("total_balance", {"value": "0.00", "currency_code": "USD"}) if balances else {"value": "0.00", "currency_code": "USD"}

def process_payment(email, amount, currency="USD"):
    token = session.get("oauth_token")
    if not token:
        raise Exception("Missing OAuth token")

    url = "https://api-m.sandbox.paypal.com/v2/checkout/orders"
    headers = {
        'Authorization': f"Bearer {token['access_token']}",
        'Content-Type': 'application/json'
    }

    payload = {
        "intent": "CAPTURE",
        "purchase_units": [{
            "amount": {
                "currency_code": currency,  
                "value": f"{amount:.2f}"
            }
        }],
        "application_context": {
            "return_url": "http://127.0.0.1:5000/capture_payment",
            "cancel_url": "http://127.0.0.1:5000/dashboard"
        }
    }

    res = requests.post(url, headers=headers, json=payload)
    if res.status_code == 201:
        data = res.json()
        for link in data.get('links', []):
            if link.get('rel') == 'approve':
                approval_url = link.get('href')
                return approval_url, data['id']
        raise Exception("No approval URL found in PayPal response")
    else:
        print("PayPal Error:", res.text)
        return None, None

def capture_order(order_id):
    token = session.get("oauth_token")
    if not token:
        raise Exception("Missing OAuth token")

    url = f"https://api-m.sandbox.paypal.com/v2/checkout/orders/{order_id}/capture"
    headers = {
        'Authorization': f"Bearer {token['access_token']}",
        'Content-Type': 'application/json'
    }

    res = requests.post(url, headers=headers)
    if res.status_code in (200, 201):
        data = res.json()
        status = data.get('status')
        purchase_unit = data.get('purchase_units', [{}])[0]
        payments = purchase_unit.get('payments', {})
        captures = payments.get('captures', [{}])
        capture_info = captures[0] if captures else {}

        amount = capture_info.get('amount', {}).get('value', '0.00')
        payer = data.get('payer', {})
        payer_name = payer.get('name', {}).get('given_name', 'Unknown')
        payer_surname = payer.get('name', {}).get('surname', '')
        payer_email = payer.get('email_address', '')
        payer_id = payer.get('payer_id', '')

        return {
            "status": status,
            "amount": amount,
            "payer_name": payer_name,
            "payer_surname": payer_surname,
            "payer_email": payer_email,
            "payer_id": payer_id,
            "order_id": order_id
        }
    else:
        print("PayPal capture error:", res.text)
        return None
