#!/usr/bin/env python3
"""Reliable cross-platform Google Sign-In hotkey helper.

Primary mode uses Selenium (DOM-based, more reliable).
Fallback mode uses PyAutoGUI keyboard input when Selenium is unavailable.
"""

from __future__ import annotations

import os
import platform
import threading
import time
import webbrowser
from dataclasses import dataclass
from typing import Optional

import pyautogui
from pynput import keyboard as kb

SIGNIN_URL = (
    "https://accounts.google.com/signin/v2/identifier"
    "?hl=en&passive=true&continue=https%3A%2F%2Fwww.google.com%2F"
    "&ec=GAZAmgQ&flowName=GlifWebSignIn&flowEntry=ServiceLogin"
)


def _load_tts_engine() -> Optional[object]:
    try:
        import pyttsx3

        engine = pyttsx3.init()
        engine.setProperty("rate", 165)
        return engine
    except Exception:
        return None


@dataclass(frozen=True)
class Config:
    email: str
    password: str
    page_load_wait_s: float = 2.0
    password_load_wait_s: float = 1.5
    post_submit_wait_s: float = 1.0
    prefer_selenium: bool = True


class GoogleSignInShortcut:
    def __init__(self, config: Config):
        self.config = config
        self.tts = _load_tts_engine()
        self._lock = threading.Lock()

    def speak(self, message: str) -> None:
        print(message)
        if self.tts is not None:
            try:
                self.tts.say(message)
                self.tts.runAndWait()
            except Exception:
                pass

    def run_sign_in_flow(self) -> None:
        """Run once per hotkey press; guarded to prevent overlapping runs."""
        if not self._lock.acquire(blocking=False):
            self.speak("Sign-in flow already running. Please wait.")
            return

        try:
            self.speak("Starting Google sign-in.")
            if self.config.prefer_selenium and self._run_selenium_flow():
                self.speak("Sign-in submitted. Complete MFA if prompted.")
                return

            self.speak("Selenium unavailable. Using keyboard fallback automation.")
            self._run_pyautogui_fallback()
            self.speak("Sign-in submitted. Complete MFA if prompted.")
        finally:
            self._lock.release()

    def _run_selenium_flow(self) -> bool:
        """DOM-based flow with explicit waits. Returns True on success."""
        try:
            from selenium import webdriver
            from selenium.webdriver.common.by import By
            from selenium.webdriver.common.keys import Keys
            from selenium.webdriver.support import expected_conditions as EC
            from selenium.webdriver.support.ui import WebDriverWait
            from webdriver_manager.chrome import ChromeDriverManager
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
        except Exception:
            return False

        driver = None
        try:
            options = Options()
            options.add_argument("--start-maximized")
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)

            wait = WebDriverWait(driver, 20)
            driver.get(SIGNIN_URL)

            email_input = wait.until(EC.element_to_be_clickable((By.ID, "identifierId")))
            email_input.clear()
            email_input.send_keys(self.config.email)
            email_input.send_keys(Keys.ENTER)

            password_input = wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='password']"))
            )
            password_input.clear()
            password_input.send_keys(self.config.password)
            password_input.send_keys(Keys.ENTER)

            time.sleep(self.config.post_submit_wait_s)
            return True
        except Exception as exc:
            self.speak(f"Selenium flow failed: {exc}")
            return False
        finally:
            if driver is not None:
                # Keep window open shortly so user can see next step, then detach by not quitting.
                pass

    def _run_pyautogui_fallback(self) -> None:
        webbrowser.open(SIGNIN_URL, new=2)
        time.sleep(self.config.page_load_wait_s)

        pyautogui.typewrite(self.config.email, interval=0.02)
        pyautogui.press("enter")

        time.sleep(self.config.password_load_wait_s)
        pyautogui.typewrite(self.config.password, interval=0.02)
        pyautogui.press("enter")


def platform_hotkey() -> str:
    system = platform.system().lower()
    if system in {"windows", "darwin"}:
        return "<cmd>+<alt>+g"
    return "<ctrl>+<alt>+g"


def load_config_from_env() -> Config:
    email = os.getenv("GOOGLE_EMAIL", "").strip()
    password = os.getenv("GOOGLE_PASSWORD", "").strip()

    if not email or not password:
        raise SystemExit(
            "Missing credentials. Set GOOGLE_EMAIL and GOOGLE_PASSWORD environment variables."
        )

    prefer_selenium = os.getenv("GOOGLE_SHORTCUT_USE_SELENIUM", "1") not in {"0", "false", "False"}

    return Config(email=email, password=password, prefer_selenium=prefer_selenium)


def main() -> None:
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.1

    app = GoogleSignInShortcut(load_config_from_env())
    hotkey = platform_hotkey()
    app.speak(f"Shortcut ready. Press {hotkey} to start Google sign-in.")

    with kb.GlobalHotKeys({hotkey: app.run_sign_in_flow}) as listener:
        listener.join()


if __name__ == "__main__":
    main()
