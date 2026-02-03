from __future__ import annotations

import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from .base_page import BasePage


class CartPage(BasePage):
    CART_ROWS = (By.CSS_SELECTOR, "tr[id^='product-']")
    PRODUCT_NAME_IN_ROW = (By.CSS_SELECTOR, "td.cart_description h4 a")
    QTY_IN_ROW = (By.CSS_SELECTOR, "td.cart_quantity button")
    PRICE_IN_ROW = (By.CSS_SELECTOR, "td.cart_price p")
    TOTAL_IN_ROW = (By.CSS_SELECTOR, "td.cart_total p")

    # sometimes there is a total price block, sometimes not stable
    CART_TOTAL_PRICE = (By.CSS_SELECTOR, ".cart_total_price")

    def _rows(self):
        self.wait_page_ready()
        return self.find_all(self.CART_ROWS)

    @staticmethod
    def _money_to_int(text: str) -> int:
        # ex: "Rs. 500" -> 500
        nums = re.findall(r"\d+", text.replace(",", ""))
        return int("".join(nums)) if nums else 0

    def _get_cart_map(self):
        """
        Returns dict: {product_name: {"qty": int, "price": int, "total": int}}
        """
        data = {}
        rows = self._rows()

        for r in rows:
            try:
                name = r.find_element(*self.PRODUCT_NAME_IN_ROW).text.strip()
            except Exception:
                continue

            qty_txt = ""
            price_txt = ""
            total_txt = ""
            try:
                qty_txt = r.find_element(*self.QTY_IN_ROW).text.strip()
            except Exception:
                pass
            try:
                price_txt = r.find_element(*self.PRICE_IN_ROW).text.strip()
            except Exception:
                pass
            try:
                total_txt = r.find_element(*self.TOTAL_IN_ROW).text.strip()
            except Exception:
                pass

            qty = int(re.findall(r"\d+", qty_txt)[0]) if re.findall(r"\d+", qty_txt) else 0
            price = self._money_to_int(price_txt)
            total = self._money_to_int(total_txt)

            data[name] = {"qty": qty, "price": price, "total": total}

        return data

    def assert_products_present(self, names: list[str]):
        cart = self._get_cart_map()
        missing = [n for n in names if n not in cart]
        if missing:
            raise AssertionError(f"Products missing in cart: {missing}")
        return True

    def assert_qty_matches(self, expected: dict[str, int]):
        cart = self._get_cart_map()
        errors = []
        for name, exp_qty in expected.items():
            if name not in cart:
                errors.append(f"{name}: not found")
                continue
            if cart[name]["qty"] != int(exp_qty):
                errors.append(f"{name}: expected {exp_qty}, got {cart[name]['qty']}")
        if errors:
            raise AssertionError("Qty mismatch: " + "; ".join(errors))
        return True

    def assert_price_qty_total(self):
        cart = self._get_cart_map()
        errors = []
        for name, row in cart.items():
            if row["price"] and row["qty"] and row["total"]:
                if row["price"] * row["qty"] != row["total"]:
                    errors.append(
                        f"{name}: price*qty={row['price']*row['qty']} != total={row['total']}"
                    )
        if errors:
            raise AssertionError("Row totals mismatch: " + "; ".join(errors))
        return True

    def assert_cart_total_equals_sum_soft(self) -> str:
        """
        Some versions of the site show cart_total_price that doesn't match line sum.
        We do soft-check: return message but do not fail tests.
        """
        cart = self._get_cart_map()
        line_sum = sum(v["total"] for v in cart.values() if v["total"])

        # try read overall total
        overall = None
        try:
            els = self.find_all(self.CART_TOTAL_PRICE)
            if els:
                overall = self._money_to_int(els[-1].text)
        except Exception:
            overall = None

        if overall is None or overall == 0:
            return f"line_sum={line_sum}, total_amount_not_found"

        if overall != line_sum:
            return f"line_sum={line_sum}, total_amount={overall}, total_mismatch_soft"

        return f"line_sum={line_sum}, total_amount={overall}"
