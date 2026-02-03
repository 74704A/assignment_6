from __future__ import annotations

from .base_page import BasePage


class HomePage(BasePage):
    URL = "https://automationexercise.com/"

    def open_home(self):
        self.open(self.URL)
        self.wait_ready()
        self.hide_ads_and_overlays()
        return self
