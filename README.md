# Google Sign-In Shortcut (More Reliable + Cross-Platform)

Global shortcut that starts Google sign-in on desktop:

- **Windows:** `Win + Alt + G`
- **macOS:** `Command + Option + G`
- **Linux:** `Ctrl + Alt + G`

## Reliability improvements

This version is more reliable than coordinate-click automation:

1. **Primary mode: Selenium DOM automation** (waits for actual page elements).
2. **Fallback mode: keyboard automation** with `pyautogui` if Selenium is unavailable.
3. **Run lock** prevents double-triggering while one sign-in is in progress.
4. **Credentials via environment variables** (no secrets in source code).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configure credentials

```bash
export GOOGLE_EMAIL="you@example.com"
export GOOGLE_PASSWORD="your_password"
```

Optional: disable Selenium mode

```bash
export GOOGLE_SHORTCUT_USE_SELENIUM=0
```

## Run

```bash
python google_signin_shortcut.py
```

Then press your OS hotkey.

## Important notes

- MFA/2FA approval still happens on your trusted device.
- Google may add anti-bot checks; no automation can guarantee login success every time.
- For production or multi-user apps, use OAuth instead of password typing.
