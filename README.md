# LigalaizAI

Telegram AI bot powered by DeepSeek.

## Environment variables

Set these variables in the Amvera project settings. Do not commit real keys to GitHub.

- `TELEGRAM_BOT_TOKEN` — token from Telegram BotFather
- `DEEPSEEK_API_KEY` — API key from DeepSeek
- `DEEPSEEK_MODEL` — optional; defaults to `deepseek-chat`

## Deploy on Amvera

1. Create an application in Amvera.
2. Connect/import this GitHub repository: `bfghsdfg/LigalaizAI`.
3. Make sure the project uses the configuration from `amvera.yml`.
4. Add the three environment variables above in the Amvera project settings.
5. Start a build/deploy and check the application logs.

The bot uses Telegram long polling, so it does not need a public web port.

## Local run

Install dependencies with `pip install -r requirements.txt`, set the environment variables, then run `python main.py`.
