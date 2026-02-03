from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage


class ProductsPage(BasePage):
    URL = "https://automationexercise.com/products"

    SEARCH_INPUT = (By.ID, "search_product")
    SEARCH_BTN = (By.ID, "submit_search")

    RESULTS_CONTAINER = (By.CSS_SELECTOR, ".features_items")
    ANY_VIEW_PRODUCT = (By.CSS_SELECTOR, ".features_items a[href*='/product_details/']")

    def open_products(self):
        self.open(self.URL)
        self.wait_ready()
        self.find_visible(self.SEARCH_INPUT, timeout=30)
        return self

    def search(self, name: str):
        self.safe_type(self.SEARCH_INPUT, name, clear=True)
        self.safe_click(self.SEARCH_BTN)
        WebDriverWait(self.driver, 30).until(EC.presence_of_element_located(self.RESULTS_CONTAINER))
        self.dismiss_overlays()
        return self

    # ---- Old method name your project calls ----
    def open_first_product_details(self):
        self.dismiss_overlays()
        link = WebDriverWait(self.driver, 30).until(EC.presence_of_element_located(self.ANY_VIEW_PRODUCT))
        self.scroll_into_view(link)
        self.dismiss_overlays()
        try:
            link.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", link)
        self.wait_url_contains("/product_details/", timeout=30)
        self.wait_ready()
        self.dismiss_overlays()
        return True

    # ---- Method used by your DDT ----
    def open_product_details_from_results(self, product_name: str):
        self.dismiss_overlays()

        # Find the product name text in results
        name_xpath = f"//*[contains(@class,'features_items')]//*[normalize-space()='{product_name}']"
        name_el = WebDriverWait(self.driver, 30).until(
            EC.presence_of_element_located((By.XPATH, name_xpath))
        )
        self.scroll_into_view(name_el)
        self.dismiss_overlays()

        # Find nearest product_details link inside its card/container
        candidates = [
            (By.XPATH, f"//*[normalize-space()='{product_name}']/ancestor::*[contains(@class,'product-image-wrapper')][1]//a[contains(@href,'/product_details/')]"),
            (By.XPATH, f"//*[normalize-space()='{product_name}']/ancestor::*[contains(@class,'single-products')][1]//a[contains(@href,'/product_details/')]"),
            (By.XPATH, f"//*[normalize-space()='{product_name}']/ancestor::*[contains(@class,'col-sm-4')][1]//a[contains(@href,'/product_details/')]"),
        ]

        link = None
        for loc in candidates:
            try:
                link = WebDriverWait(self.driver, 8).until(EC.presence_of_element_located(loc))
                break
            except Exception:
                continue

        if link is None:
            # fallback
            return self.open_first_product_details()

        self.scroll_into_view(link)
        self.dismiss_overlays()
        try:
            link.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", link)

        self.wait_url_contains("/product_details/", timeout=30)
        self.wait_ready()
        self.dismiss_overlays()
        return True
