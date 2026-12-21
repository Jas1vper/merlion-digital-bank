# Merlion Digital Bank

**A Flask-Based Foreign Exchange Web Application**

Merlion Digital Bank is a web application developed as an academic project to demonstrate the integration of financial services, foreign exchange information, market data, and online payment functionality.

The application combines external financial APIs with a web-based interface to explore how digital banking and foreign exchange platforms can work.

---

##  Project Overview

This project was developed to apply practical programming and web development skills through the creation of a simulated digital banking platform.

Users can explore foreign exchange rates, view financial news, access historical market information, and experience a simulated payment process through PayPal Sandbox.

## Key Features

### Foreign Exchange Services
- Retrieve foreign exchange rates using ExchangeRate-API.
- Display currency exchange information.
- Explore currency conversion functionality.

### Interactive Financial Charts
- Retrieve historical market data using Polygon.io.
- Display historical financial information.
- Visualise market data through interactive charts using Lightweight Charts.

###  Financial News
- Retrieve financial news using NewsAPI.
- Display financial news through a dedicated web page.

###  PayPal Sandbox Integration
- Implement PayPal OAuth 2.0 authentication.
- Connect to PayPal Sandbox services.
- Create test payment orders.
- Redirect users to PayPal for payment approval.
- Capture test payments and display transaction results.

**Note:** PayPal Sandbox is used for demonstration and testing. No real money is transferred.

---

##  Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Frontend functionality |
| Jinja2 | Dynamic HTML templates |
| Requests | HTTP API communication |
| OAuth 2.0 | PayPal authentication |
| ExchangeRate-API | Foreign exchange data |
| NewsAPI | Financial news |
| Polygon.io | Historical market data |
| Lightweight Charts | Interactive financial charts |
| PayPal Sandbox | Test payment integration |

---

##  Project Structure

```text
fx_webapp/
│
├── app.py
├── fx_api.py
├── paypal_api.py
├── requirements.txt
│
├── images/
│   └── merlions.jpeg
│
└── templates/
    ├── index.html
    ├── services.html
    ├── fx_chart.html
    ├── fx_news.html
    └── order_result.html
```

---

##  Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Jas1vper/merlion-digital-bank.git
```

### 2. Navigate to the project folder

```bash
cd merlion-digital-bank
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install the required dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a local `.env` file in the project directory and configure the required API credentials:

```env
FLASK_SECRET_KEY=your_secret_key
EXCHANGE_RATE_API_KEY=your_exchange_rate_api_key
POLYGON_API_KEY=your_polygon_api_key
NEWS_API_KEY=your_news_api_key
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_CLIENT_SECRET=your_paypal_client_secret
```

Do not upload your `.env` file or expose API credentials publicly.

### 7. Run the application

```bash
python app.py
```

### 8. Open the application

Visit:

http://127.0.0.1:5000/

---

## 🧪 Payment Testing

The application integrates PayPal Sandbox to demonstrate a simulated online payment workflow.

Testing can be performed using PayPal Sandbox buyer and business accounts through the PayPal Developer Dashboard.

[PayPal Developer Dashboard](https://developer.paypal.com/dashboard/)

---

##  Learning Outcomes

This project provided practical experience in:

- Developing a web application using Python and Flask.
- Integrating multiple third-party REST APIs.
- Implementing OAuth 2.0 authentication.
- Retrieving and displaying financial information.
- Creating interactive financial data visualisations.
- Implementing a simulated online payment workflow.
- Connecting frontend templates with backend application logic.

---

##  Disclaimer

This project was developed for educational and academic purposes only.

Merlion Digital Bank is a demonstration application and is not a real banking platform. It does not provide actual banking, financial advisory, or real-money payment services.

All payment functionality is intended for PayPal Sandbox testing.

---

##  Author

**Jas1vper** or me 

GitHub: https://github.com/Jas1vper

