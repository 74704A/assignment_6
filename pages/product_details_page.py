from __future__ import annotations

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .base_page import BasePage


class ProductDetailsPage(BasePage):
    QTY_INPUT = (By.ID, "quantity")
    ADD_TO_CART_BTN = (By.CSS_SELECTOR, "button.cart")

    MODAL = (By.ID, "cartModal")
    CONTINUE_BTN = (By.CSS_SELECTOR, "#cartModal .modal-footer button.btn.btn-success.close-modal")
    VIEW_CART_LINK = (By.CSS_SELECTOR, "#cartModal a[href*='/view_cart']")

    def set_quantity(self, qty: int):
        qty = int(qty)
        self.wait_ready()
        self.dismiss_overlays()

        # 1) wait input present
        inp = self.find_present(self.QTY_INPUT, timeout=30)
        self.scroll_into_view(inp)

        # 2) JS set value (fix ElementNotInteractable on remote)
        self.driver.execute_script(
            """
            const el = arguments[0];
            const val = arguments[1];
            el.focus();
            el.value = '';
            el.value = String(val);
            el.dispatchEvent(new Event('input', {bubbles:true}));
            el.dispatchEvent(new Event('change', {bubbles:true}));
            """,
            inp, qty
        )

        # 3) tiny pause for UI
        time.sleep(0.2)
        return True

    def add_to_cart(self, view_cart_after: bool = False):
        self.wait_ready()
        self.dismiss_overlays()

        # click Add to cart with JS fallback
        btn = self.find_clickable(self.ADD_TO_CART_BTN, timeout=30)
        self.scroll_into_view(btn)
        try:
            btn.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", btn)

        # wait modal visible
        WebDriverWait(self.driver, 30).until(EC.visibility_of_element_located(self.MODAL))
        self.dismiss_overlays()

        if view_cart_after:
            link = self.find_present(self.VIEW_CART_LINK, timeout=30)
            self.scroll_into_view(link)
            try:
                link.click()
            except Exception:
                self.driver.execute_script("arguments[0].click();", link)

            self.wait_url_contains("/view_cart", timeout=30)
            self.wait_ready()
            self.dismiss_overlays()
            return True

        # Continue shopping (safe)
        try:
            cont = self.find_present(self.CONTINUE_BTN, timeout=10)
            self.scroll_into_view(cont)
            try:
                cont.click()
            except Exception:
                self.driver.execute_script("arguments[0].click();", cont)
        except Exception:
            pass

        time.sleep(0.3)
        self.dismiss_overlays()
        return True
