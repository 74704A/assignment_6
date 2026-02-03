# Assignment 6 — Data-Driven & Cross-Browser Automated Testing (AutomationExercise)

Website:
- https://automationexercise.com/
- Login: https://automationexercise.com/login
- Cart: https://automationexercise.com/view_cart
- Checkout: https://automationexercise.com/checkout

## Setup (macOS)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## Test Data
Put Excel file at: data/test_data.xlsx
Sheet name: Cases
Columns: case_id, test_type, product1, qty1, product2, qty2, subscription_email, expected_result, expected_message, status, actual_message

## Run locally
pytest --html=reports/report.html --self-contained-html

## Run on BrowserStack (example: 2 browsers)
export RUN_REMOTE=1
export BROWSERSTACK_USERNAME=...
export BROWSERSTACK_ACCESS_KEY=...

# Chrome
export BS_BROWSER=Chrome
export BS_OS=Windows
export BS_OS_VERSION=11
pytest --html=reports/bs_chrome.html --self-contained-html

# Firefox
export BS_BROWSER=Firefox
pytest --html=reports/bs_firefox.html --self-contained-html
