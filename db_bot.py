"""Telegram bot that answers questions about a listings database with
read-only SQL.

This is a demo. The translate() function is a stub with a few canned mappings
instead of a model, and the database is the fake one from seed.py. The real
version runs in n8n (see workflow.n8n.json), where a model turns the question
into SQL. The part worth reading in both is the guard: is_read_only(), which
refuses anything that is not a single SELECT.
"""
from __future__ import annotations
import argparse
import os
import re
import sqlite3

DB = "demo.db"

# A real bot sends the question to a model and gets SQL back. For the demo we
# map a few phrases, so it runs with no key.
CANNED = {
    "how many listings": "SELECT COUNT(*) AS listings FROM listings",
    "listings this week": "SELECT COUNT(*) AS listings FROM listings "
                          "WHERE first_seen >= date('now','-7 day')",
    "top matches": "SELECT title, score FROM listings "
                   "WHERE score >= 6 ORDER BY score DESC LIMIT 5",
    "web app": "SELECT title, score FROM listings "
               "WHERE category = 'Web apps' ORDER BY score DESC LIMIT 10",
}


def translate(question: str) -> str | None:
    q = question.strip().lower()
    for key, sql in CANNED.items():
        if key in q:
            return sql
    return None


FORBIDDEN = re.compile(r"\b(insert|update|delete|drop|alter|create|replace|"
                       r"truncate|grant|revoke|attach|pragma)\b", re.I)


def is_read_only(sql: str) -> bool:
    """Allow a single SELECT only. Refuse writes, multiple statements and
    comments."""
    s = sql.strip().rstrip(";")
    if ";" in s:                      # a second statement
        return False
    if "--" in s or "/*" in s:        # a comment hiding something
        return False
    if not s.lower().startswith("select"):
        return False
    if FORBIDDEN.search(s):
        return False
    return True


def run(sql: str) -> list[tuple]:
    con = sqlite3.connect(DB)
    try:
        con.execute("PRAGMA query_only = ON")
        return con.execute(sql).fetchall()
    finally:
        con.close()


def answer(question: str) -> str:
    sql = translate(question)
    if sql is None:
        return "I could not turn that into a query. Try 'how many listings'."
    if not is_read_only(sql):
        return "Refused: that query is not a read-only SELECT."
    rows = run(sql)
    return "Result: " + ", ".join(str(r) for r in rows)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--demo", metavar="QUESTION",
                   help="answer one question against demo.db and exit")
    args = p.parse_args()

    if args.demo:
        print(answer(args.demo))
        return 0

    token = os.environ.get("TELEGRAM_TOKEN")
    if not token:
        print("Set TELEGRAM_TOKEN, or use --demo to try it without Telegram.")
        return 1
    from telegram.ext import ApplicationBuilder, MessageHandler, filters

    async def on_message(update, _ctx):
        await update.message.reply_text(answer(update.message.text or ""))

    app = ApplicationBuilder().token(token).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
