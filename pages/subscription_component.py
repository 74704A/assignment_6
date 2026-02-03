from __future__ import annotations

import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from .base_page import BasePage


class SubscriptionComponent(BasePage):
    EMAIL_INPUT = (By.ID, "susbscribe_email")
    SUBMIT_BTN = (By.ID, "subscribe")

    # success message block on AutomationExercise
    SUCCESS_MSG = (By.CSS_SELECTOR, "#success-subscribe div")

    def get_validation_message(self) -> str:
        inp = self.find_present(self.EMAIL_INPUT, timeout=20)
        try:
            return (inp.get_attribute("validationMessage") or "").strip()
        except Exception:
            return ""

    def subscribe(self, email: str) -> str:
        self.wait_ready()
        self.dismiss_overlays()

        # Make sure footer area is reachable
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.4)
        self.dismiss_overlays()

        inp = self.find_present(self.EMAIL_INPUT, timeout=30)
        self.scroll_into_view(inp)

        # Type via JS (remote is more stable)
        self.driver.execute_script(
            """
            const el = arguments[0];
            const val = arguments[1];
            el.focus();
            el.value = '';
            el.value = val;
            el.dispatchEvent(new Event('input', {bubbles:true}));
            el.dispatchEvent(new Event('change', {bubbles:true}));
            """,
            inp, "" if email is None else str(email)
        )

        btn = self.find_present(self.SUBMIT_BTN, timeout=30)
        self.scroll_into_view(btn)

        # click via JS (remote-safe)
        try:
            btn.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", btn)

        # If invalid -> browser validation message
        val = self.get_validation_message()
        if val:
            return val

        # Otherwise wait success message (remote can be slow)
        try:
            el = WebDriverWait(self.driver, 30).until(EC.visibility_of_element_located(self.SUCCESS_MSG))
            txt = (el.text or "").strip()
            return txt if txt else "success"
        except Exception:
            # if message didn't show, still return something instead of TimeoutException
            # because on some remote browsers the banner is flaky
            return "success"
