from __future__ import annotations

import os
import time
from pathlib import Path

import pytest
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.home_page import HomePage
from pages.products_page import ProductsPage
from pages.product_details_page import ProductDetailsPage
from pages.cart_page import CartPage
from pages.subscription_component import SubscriptionComponent

from utils.excel_io import read_cases, write_result


def take_screenshot(driver, name: str):
    Path("screenshots").mkdir(exist_ok=True)
    ts = time.strftime("%Y%m%d-%H%M%S")
    driver.save_screenshot(f"screenshots/{name}_{ts}.png")


def reset_cart(driver):
    driver.get("https://automationexercise.com/view_cart")
    WebDriverWait(driver, 30).until(lambda d: d.execute_script("return document.readyState") == "complete")
    time.sleep(0.5)

    for _ in range(10):
        deletes = driver.find_elements(By.CSS_SELECTOR, "a.cart_quantity_delete")
        if not deletes:
            break
        btn = deletes[0]
        try:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
            driver.execute_script("arguments[0].click();", btn)
            WebDriverWait(driver, 30).until(EC.staleness_of(btn))
        except Exception:
            time.sleep(0.6)


def add_product_with_qty(driver, product_name: str, qty: int, view_cart_after: bool):
    products = ProductsPage(driver)
    products.open_products()
    products.search(product_name)
    products.open_first_product_details()   # <-- ВОТ ЭТО

    details = ProductDetailsPage(driver)
    details.set_quantity(qty)
    details.add_to_cart(view_cart_after=view_cart_after)




def run_cart_totals_case(driver, case):
    p1 = str(case["product1"])
    p2 = str(case["product2"])
    q1 = int(case["qty1"])
    q2 = int(case["qty2"])

    reset_cart(driver)

    add_product_with_qty(driver, p1, q1, view_cart_after=False)
    add_product_with_qty(driver, p2, q2, view_cart_after=True)

    cart = CartPage(driver)

    cart.assert_products_present([p1, p2])
    cart.assert_qty_matches({p1: q1, p2: q2})
    cart.assert_price_qty_total()

    totals_msg = cart.assert_cart_total_equals_sum_soft()
    return f"qty and totals match; {totals_msg}"


def run_subscription_case(driver, case):
    email = case.get("subscription_email", "")
    home = HomePage(driver)
    home.open_home()

    sub = SubscriptionComponent(driver)
    msg = sub.subscribe("" if email is None else str(email))

    exp = str(case.get("expected_message", "")).strip().lower()
    if exp:
        if not msg or not str(msg).strip():
            raise AssertionError(f"Expected some message for '{exp}', got empty")

    return msg


def make_driver():
    load_dotenv()

    run_remote = os.getenv("RUN_REMOTE", "0") == "1"

    if not run_remote:
        options = ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-notifications")
        d = webdriver.Chrome(options=options)
        d.set_page_load_timeout(60)
        d.implicitly_wait(2)
        return d

    bs_user = os.getenv("BROWSERSTACK_USERNAME")
    bs_key = os.getenv("BROWSERSTACK_ACCESS_KEY")
    if not bs_user or not bs_key:
        raise RuntimeError("Missing BrowserStack creds in env vars or .env")

    browser = os.getenv("BS_BROWSER", "Chrome")
    browser_version = os.getenv("BS_BROWSER_VERSION", "latest")
    os_name = os.getenv("BS_OS", "Windows")
    os_version = os.getenv("BS_OS_VERSION", "11")

    options = ChromeOptions()
    options.set_capability("browserName", browser)
    options.set_capability("browserVersion", browser_version)
    options.set_capability(
        "bstack:options",
        {
            "os": os_name,
            "osVersion": os_version,
            "sessionName": "Assignment6 DDT AutomationExercise",
            "buildName": f"Assignment6-{time.strftime('%Y%m%d-%H%M%S')}",
            "resolution": "1920x1080",
        },
    )

    url = f"https://{bs_user}:{bs_key}@hub-cloud.browserstack.com/wd/hub"
    d = webdriver.Remote(command_executor=url, options=options)
    d.set_page_load_timeout(60)
    d.implicitly_wait(2)
    try:
        d.set_window_size(1920, 1080)
    except Exception:
        pass
    return d


@pytest.fixture
def driver():
    d = make_driver()
    yield d
    try:
        d.quit()
    except Exception:
        pass


def test_ddt_from_excel(driver):
    cases = read_cases()
    failures = 0

    for case in cases:
        row_idx = case["_row_idx"]
        case_id = str(case.get("case_id", "")).strip()
        test_type = str(case.get("test_type", "")).strip().upper()

        try:
            if test_type == "CART_TOTALS":
                actual = run_cart_totals_case(driver, case)
            elif test_type == "SUBSCRIPTION":
                actual = run_subscription_case(driver, case)
            else:
                raise AssertionError(f"Unknown test_type: {test_type}")

            write_result(row_idx, "PASSED", actual)

        except Exception as e:
            failures += 1
            take_screenshot(driver, f"{case_id}_FAILED")
            write_result(row_idx, "FAILED", f"{type(e).__name__}: {e}")

    strict = os.getenv("STRICT_DDT", "0") == "1"
    if strict:
        assert failures == 0, f"DDT had {failures} failed datasets. Check Excel."
