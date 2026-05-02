# QAD WebShell Downloader

Python + Playwright automation skeleton for downloading files from QAD WebShell:

`https://hsio.qad.com/clouderp/#/view/webshell/home`

The site is behind SSO, so this project launches a real Chrome/Chromium browser with a persistent profile. You can complete login manually, including MFA, and the session can be reused on later runs.

## 1. Setup

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env
```

Optional: if you want Playwright to use your installed Chrome channel instead of bundled Chromium, run with `--channel chrome`.

## 2. First run: manual SSO login

```bash
python -m qad_downloader.main --manual-login
```

A browser opens. Log in manually. After the QAD home page is visible, return to the terminal and press Enter. The authenticated browser profile is saved in `.browser-profile`.

## 3. Download mode

Because QAD screens and file buttons vary by customer configuration, the downloader accepts CSS selectors and optional navigation steps.

Examples:

```bash
python -m qad_downloader.main \
  --click "text=Reports" \
  --click "text=Export" \
  --download-selector "text=Download" \
  --filename-prefix qad_export
```

Or use a JSON workflow:

```bash
python -m qad_downloader.main --workflow workflows/example_download.json
```

## 4. Find selectors

Run Playwright codegen while logged in:

```bash
python -m playwright codegen --user-data-dir=.browser-profile https://hsio.qad.com/clouderp/#/view/webshell/home
```

Click through the site and copy stable selectors such as `get_by_text`, `get_by_role`, or CSS selectors.

## Notes

- Keep `.browser-profile` private. It may contain cookies or SSO tokens.
- This project does not bypass SSO or MFA. It only pauses for manual login.
- If a session expires, rerun with `--manual-login`.
