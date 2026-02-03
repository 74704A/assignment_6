from __future__ import annotations

import time
from typing import Tuple

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver, WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    StaleElementReferenceException,
    ElementClickInterceptedException,
    ElementNotInteractableException,
)


class BasePage:
    BASE_URL = "https://automationexercise.com"

    def __init__(self, driver: WebDriver, timeout: int = 30):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    # -------------------------
    # Page ready / URL waits
    # -------------------------
    def wait_page_ready(self, timeout: int = 20) -> bool:
        """Never hangs forever. Accepts interactive/complete (ads may block complete)."""
        end = time.time() + timeout
        while time.time() < end:
            try:
                state = self.driver.execute_script("return document.readyState")
                if state in ("interactive", "complete"):
                    time.sleep(0.2)
                    return True
            except Exception:
                pass
            time.sleep(0.2)
        return False

    # Backward compatible aliases (важно!)
    def wait_ready(self, timeout: int = 20):
        return self.wait_page_ready(timeout=timeout)

    def wait_page_loaded(self, timeout: int = 20):
        return self.wait_page_ready(timeout=timeout)
    
    def wait_url_contains(self, part: str, timeout: int = 20):
        w = WebDriverWait(self.driver, timeout)
        return w.until(lambda d: part in (d.current_url or ""))


    # -------------------------
    # Find helpers
    # -------------------------
    def find(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        w = WebDriverWait(self.driver, timeout)
        return w.until(EC.presence_of_element_located(locator))

    def visible(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        w = WebDriverWait(self.driver, timeout)
        return w.until(EC.visibility_of_element_located(locator))

    def clickable(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        w = WebDriverWait(self.driver, timeout)
        return w.until(EC.element_to_be_clickable(locator))

    def find_all(self, locator: Tuple[str, str]) -> list[WebElement]:
        return self.driver.find_elements(*locator)

    # Backward compatible names used by your old code
    def find_visible(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        return self.visible(locator, timeout=timeout)

    def find_clickable(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        return self.clickable(locator, timeout=timeout)

    def find_present(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        return self.find(locator, timeout=timeout)

    def wait_clickable(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        return self.clickable(locator, timeout=timeout)

    def wait_visible(self, locator: Tuple[str, str], timeout: int = 20) -> WebElement:
        return self.visible(locator, timeout=timeout)

    # -------------------------
    # Scrolling
    # -------------------------
    def scroll_into_view(self, el: WebElement):
        try:
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        except Exception:
            pass

    # -------------------------
    # Overlays / Ads (google vignette)
    # -------------------------
    def dismiss_overlays(self):
        # Remove #google_vignette hash if present
        try:
            cur = self.driver.current_url or ""
            if "#google_vignette" in cur:
                self.driver.get(cur.replace("#google_vignette", ""))
                time.sleep(0.6)
        except Exception:
            pass

        # ESC sometimes closes overlays
        try:
            from selenium.webdriver.common.keys import Keys
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        except Exception:
            pass

        # Remove common ad iframes
        try:
            self.driver.execute_script(
                """
                const iframes = Array.from(document.querySelectorAll(
                  'iframe[id^="aswift"], iframe[src*="doubleclick"], iframe[title="Advertisement"]'
                ));
                for (const fr of iframes) { try { fr.remove(); } catch(e) {} }
                const divs = Array.from(document.querySelectorAll(
                  'div[id*="google_vignette"], div[class*="vignette"]'
                ));
                for (const d of divs) { try { d.remove(); } catch(e) {} }
                """
            )
        except Exception:
            pass

    # Backward compatible alias (used by your HomePage)
    def hide_ads_and_overlays(self):
        return self.dismiss_overlays()

    # -------------------------
    # Safe click/type
    # -------------------------
    def safe_click(self, locator: Tuple[str, str], timeout: int = 20):
        self.dismiss_overlays()
        el = self.clickable(locator, timeout=timeout)
        self.scroll_into_view(el)
        try:
            el.click()
            return
        except (ElementClickInterceptedException, ElementNotInteractableException, StaleElementReferenceException):
            self.dismiss_overlays()
            el = self.clickable(locator, timeout=timeout)
            self.scroll_into_view(el)
            self.driver.execute_script("arguments[0].click();", el)

    def safe_type(self, locator: Tuple[str, str], text: str, timeout: int = 20, clear: bool = True):
        self.dismiss_overlays()
        el = self.visible(locator, timeout=timeout)
        self.scroll_into_view(el)
        if clear:
            try:
                el.clear()
            except Exception:
                pass
        el.send_keys(text)

    # -------------------------
    # Open
    # -------------------------
    def open(self, path: str):
        url = path if path.startswith("http") else f"{self.BASE_URL}{path}"
        url = url.replace("#google_vignette", "")
        self.driver.get(url)
        self.wait_page_ready(timeout=15)
        self.dismiss_overlays()
