# db-bot

A demo of a Telegram bot that answers questions about a database in plain
language. You ask "how many orders last week", the bot turns that into a
read-only SQL query, runs it against the database, and replies with the
result.

This repository is a sanitised demo. It ships with a tiny SQLite database of
fake orders and a stub translator, so you can run it end to end without any
real data, keys or client schema. The part that turns a question into SQL is
left as a stub you plug your own model into.

## Why the guard matters

The point worth copying here is the guard around the query. A bot that writes
SQL from free text must never run whatever it produces. In `db_bot.py` the
query is checked before it runs: it has to be a single `SELECT`, with no
`INSERT`, `UPDATE`, `DELETE`, `DROP`, no second statement and no comment. If a
query fails the check, the bot refuses it instead of running it.

```mermaid
flowchart LR
    A[Question in Telegram] --> B[Translate to SQL]
    B --> C{Read-only SELECT?}
    C -- no --> D[Refuse]
    C -- yes --> E[Run on the database]
    E --> F[Reply with the result]
```

## Run the demo

```bash
pip install -r requirements.txt
python seed.py          # creates demo.db with fake orders
python db_bot.py --demo "how many orders"   # runs one question, no Telegram needed
```

The `--demo` flag runs a single question against the demo database and prints
the result, so you can see the guard and the query without setting up a bot
token. To run it as a real Telegram bot, set `TELEGRAM_TOKEN` and run
`python db_bot.py`.

## License

MIT. See LICENSE.

---

Built by Dawid Osiecki. I build bots and automations with Python and AI.
More at https://deos.work
