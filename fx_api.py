import requests
from datetime import datetime

# ========= Current FX Rates =========
API_KEY = "2825d40ceae15c84f9a9136e"  # ExchangeRate-API key

def get_fx_rates(base="SGD"):
    """
    Returns FX rates as a dictionary like: {"USD/SGD": 0.74, "EUR/SGD": 0.68, ...}
    """
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{base}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        rates = data.get("conversion_rates", {})

        # Remove base currency to avoid self-reference
        if base in rates:
            rates.pop(base)

        # Build currency pairs like "USD/SGD"
        pairs = {f"{currency}/{base}": rate for currency, rate in rates.items()}

        return pairs
    except requests.exceptions.RequestException as err:
        print(f"Error fetching FX rates: {err}")
        return {}

# ========= Historical FX Data =========
def get_historical_fx_data(pair="C:USDSGD", start_date="2024-07-01", end_date="2024-07-07"):
    """
    Returns historical closing prices for the given FX pair from Polygon.io
    """
    api_key = "rDHlOYzLBWjHiwd8Pmv2mnBthN3Qd88b"  # Polygon.io key
    url = (
        f"https://api.polygon.io/v2/aggs/ticker/{pair}/range/1/day/"
        f"{start_date}/{end_date}?adjusted=true&sort=asc&apiKey={api_key}"
    )

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        results = data.get("results", [])

        historical = []
        for item in results:
            date_str = datetime.datetime.utcfromtimestamp(item["t"] / 1000).strftime('%Y-%m-%d')
            close_price = item["c"]
            historical.append({
                "date": date_str,
                "close": round(close_price, 4)
            })

        return historical
    except Exception as e:
        return [{"date": "N/A", "close": f"Error: {str(e)}"}]
def get_fx_news():
    api_key = "ee713549089f44d9a0fcf9aff81f991c"  # Your NewsAPI key
    query = (
    "forex OR \"foreign exchange\" OR \"currency market\" OR "
    "\"currency trading\" OR \"FX market\" OR \"exchange rate\" OR "
    "\"currency volatility\" OR \"forex rates\" OR \"forex news\""
)
    url = (
        "https://newsapi.org/v2/everything?"
        f"q={requests.utils.quote(query)}&"
        "language=en&"
        "sortBy=publishedAt&"
        "pageSize=6&"
        f"apiKey={api_key}"
    )

    news_items = []
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        articles = data.get("articles", [])

        for item in articles:
            image_url = item.get("urlToImage")
            if not image_url:
                continue

            published_raw = item.get("publishedAt", "")
            try:
                published_dt = datetime.datetime.strptime(published_raw, "%Y-%m-%dT%H:%M:%SZ")
                published_str = published_dt.strftime("%b %d, %Y %H:%M UTC")
            
            except Exception:
                published_str = published_raw
                time_ago = ""

            news_items.append({
                "title": item.get("title", "No Title"),
                "url": item.get("url", "#"),
                "published_utc": published_str,
                "description": item.get("description", ""),
                "image_url": image_url,
            })

        if not news_items:
            news_items.append({
                "title": "No news with images found for foreign exchange topics.",
                "url": "#",
                "published_utc": "",
                "description": "",
                "image_url": "",
            })

    except Exception as e:
        news_items.append({
            "title": f"Error fetching news: {str(e)}",
            "url": "#",
            "published_utc": "",
            "description": "",
            "image_url": "",
        })

    return news_items


API_KEY = "2825d40ceae15c84f9a9136e"  

# 1. Get all rates using USD as base (return all currencies dynamically)
def get_latest_usd_rates():
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/USD"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        rates = data.get("conversion_rates", {})
        return {
            "timestamp": timestamp,
            "rates": rates  # return all currencies and their rates
        }
    except requests.exceptions.RequestException as err:
        return {"error": f"Failed to fetch USD rates: {err}"}

# 2. Convert a specific amount from USD to any currency dynamically
def convert_usd_to_currency(amount, target_currency):
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair/USD/{target_currency}/{amount}"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return {
            "input_amount": amount,
            "target_currency": target_currency,
            "converted_amount": data.get("conversion_result", "N/A")
        }
    except requests.exceptions.RequestException as err:
        return {"error": f"Conversion error for USD -> {target_currency}: {err}"}

# 3. Get all rates using any base currency dynamically
def get_rates_with_base(base_currency):
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{base_currency}"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        rates = data.get("conversion_rates", {})
        return {
            "base_currency": base_currency,
            "rates": rates  # all conversion rates for that base
        }
    except requests.exceptions.RequestException as err:
        return {"error": f"Failed to fetch {base_currency}-based rates: {err}"}

# 4. Convert from any base currency to any target currency
def convert_between_currencies(base_currency, target_currency, amount):
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/pair/{base_currency}/{target_currency}/{amount}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        return {
            "base_currency": base_currency,
            "target_currency": target_currency,
            "input_amount": amount,
            "converted_amount": data.get("conversion_result", "N/A")
        }
    except requests.exceptions.RequestException as err:
        return {"error": f"Conversion error for {base_currency} -> {target_currency}: {err}"}

# For testing purposes 
if __name__ == "__main__":
    print("Latest USD-based FX Rates:")
    print(get_latest_usd_rates())

    print("\nConvert USD to SGD (e.g., $100):")
    print(convert_usd_to_currency(100, "SGD"))

    print("\nRates with SGD as Base:")
    print(get_rates_with_base("SGD"))

    print("\nConvert GBP to JPY (e.g., £50):")
    print(convert_between_currencies("GBP", "JPY", 50))


if __name__ == "__main__":
    print("---- CURRENT RATES (BASE: SGD) ----")
    current_rates = get_fx_rates()
    for pair, rate in current_rates.items():
        print(f"{pair}: {rate}")

    print("\n---- HISTORICAL RATES (USD/SGD) ----")
    history = get_historical_fx_data(
        pair="C:USDSGD",
        start_date="2024-07-01",
        end_date="2024-07-07"
    )
    for day in history:
        print(f"{day['date']}: {day['close']}")

    print("\n---- FX NEWS ----")
    for item in get_fx_news():
        print(f"- {item['title']} ({item['published_utc']}) - {item['time_ago']}")
