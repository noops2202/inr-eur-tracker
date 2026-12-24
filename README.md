# INR → EUR Tracker — Cloud setup

This project uses **GitHub Actions** to check the rate every 15 minutes and **Streamlit Community Cloud** to show a dashboard. The history and all-time low are saved in the GitHub repository.

## Important data-source limitation
The Frankfurter API provides ECB reference rates, not live intraday market quotes. The workflow polls every 15 minutes, but the ECB reference rate generally updates on working days. Repeated checks may therefore return the same rate. The tracker cannot detect market movements that its source does not publish.

## 1. Upload to GitHub
1. Create a GitHub repository named `inr-eur-tracker`. Choose **Private** if you prefer the history file not to be public.
2. Unzip this folder and open Terminal inside `inr-eur-cloud-ready`.
3. Run these commands, replacing the URL with your repository URL:

```bash
git init
git branch -M main
git add .
git commit -m "Add INR EUR cloud tracker"
git remote add origin https://github.com/YOUR-USERNAME/inr-eur-tracker.git
git push -u origin main
```

## 2. Permit the workflow to save history
In GitHub: **Repository → Settings → Actions → General → Workflow permissions**. Select **Read and write permissions**, then save.

## 3. Set up Telegram alerts (optional)
1. In Telegram, message **@BotFather**, use `/newbot`, and copy the bot token.
2. Open your new bot and send it `hello`.
3. Visit `https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates` (replace the token) and find `message` → `chat` → `id`.
4. In GitHub, go to **Settings → Secrets and variables → Actions → New repository secret**.
5. Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.

Keep the token secret; never add it to the code or commit it.

Without Telegram secrets, rate tracking still works, but alerts are only written to the workflow log.

## 4. Test GitHub Actions
Open the repository's **Actions** tab → **INR-EUR rate monitor** → **Run workflow**. Check that the run succeeds.

Scheduled runs are best-effort and can be delayed during busy periods. The 15-minute schedule is not an exact guarantee.

## 5. Deploy the dashboard
1. Go to https://share.streamlit.io/ and sign in with GitHub.
2. Choose **Create app**.
3. Select this repository, branch `main`, and file `app.py`.
4. Deploy and save the Streamlit URL.

The dashboard reads `data/rate_history.json`. GitHub Actions runs independently of your Mac. Streamlit apps may sleep after inactivity, but that does not stop the scheduled monitor.

## Run locally (optional)

```bash
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

## Alerts
- New all-time low compared with the lowest rate saved by this tracker.
- First time the rate reaches or falls below **₹96 per €1**.

The estimated euros are calculated as `INR amount ÷ INR per EUR`. Your bank or exchange provider may offer a different rate and charge fees.
