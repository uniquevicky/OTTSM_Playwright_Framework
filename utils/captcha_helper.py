import os


def get_captcha_from_tester():
    \"\"\"Use a human-entered CAPTCHA value; do not attempt OCR or CAPTCHA bypass.

    Set CAPTCHA_VALUE in the environment to avoid the prompt when using an
    approved, fixed CAPTCHA value supplied by the application team.
    \"\"\"
    value = os.getenv("CAPTCHA_VALUE")
    if value:
        return value.strip()
    return input(
        "\\nRead the CAPTCHA displayed in the open browser and enter it here: "
    ).strip()
