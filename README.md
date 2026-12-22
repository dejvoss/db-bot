# db-bot

A Telegram bot that answers questions about a database in plain language. You
ask "how many listings this week", the bot turns that into a read-only SQL
query, runs it, and replies with the answer.

The real bot runs in **n8n** (`workflow.n8n.json`): a message comes in, a model
turns it into SQL, a guard checks the SQL, Postgres runs it, and a second model
writes the reply. This repository is a sanitised version with a neutral example
schema, so it has no keys, credentials or private data in it. A small Python
file (`db_bot.py`) shows the same guard in a form you can run on your machine.

## The flow

```mermaid
flowchart LR
    A[Question in Telegram] --> B[Model: question to SQL]
    B --> C{Guard: read-only SELECT?}
    C -- no --> D[Reply: refused]
    C -- yes --> E[Run on Postgres]
    E --> F[Model: write the reply]
    F --> G[Send to Telegram]
```

## Why the guard matters

A bot that writes SQL from free text must never run whatever it produces. In
both the n8n workflow (the **Walidacja SQL** node) and `db_bot.py` the query is
checked before it runs: it has to be a single `SELECT` or `WITH ... SELECT`,
with no second statement, no comment and no write keyword. Anything else is
refused. In the n8n version the query is also wrapped in a `LIMIT`, and the
Postgres connection should be a read-only user.

## Try the Python demo

```bash
pip install -r requirements.txt
python seed.py                               # creates demo.db with fake listings
python db_bot.py --demo "how many listings"  # one question, no Telegram needed
python db_bot.py --demo "top matches"
```

To run it as a real Telegram bot, set `TELEGRAM_TOKEN` and run `python db_bot.py`.

## Import the n8n workflow

In n8n, open **Workflows > Import from File** and choose `workflow.n8n.json`.
Then set your own credentials on the Telegram, OpenAI and Postgres nodes, point
the database at your own read-only connection, and set your Telegram chat ID in
the **Tylko ja?** (only me) node so the bot answers only you.

## License

MIT. See LICENSE.

---

Built by Dawid Osiecki. I build bots and automations with n8n, Python and AI.
More at https://deos.work
