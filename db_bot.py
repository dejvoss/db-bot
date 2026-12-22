"""Telegram bot that answers questions about a database with read-only SQL.

This is a demo. The translate() function is a stub with a few canned mappings
instead of a model, and the database is the fake one from seed.py. The part
worth reading is is_read_only(), the guard that refuses anything that is not a
single SELECT.
"""
from __future__ import annotations
import argparse
import os
import re
import sqlite3
import sys

DB = "demo.db"

# A real bot sends the question to a model and gets SQL back. For the demo we
# map a few phrases, so it runs with no key.
CANNED = {
    "how many orders": "SELECT COUNT(*) AS orders FROM orders",
    "orders last week": "SELECT COUNT(*) AS orders FROM orders "
                        "WHERE created_at >= date('now','-7 day')",
    "total paid": "SELECT ROUND(SUM(total),2) AS paid FROM orders "
                  "WHERE status = 'paid'",
    "top customers": "SELECT customer, COUNT(*) AS n FROM orders "
                     "GROUP BY customer ORDER BY n DESC LIMIT 5",
}


def translate(question: str) -> str | None:
    q = question.strip().lower()
    for key, sql in CANNED.items():
        if key in q:
            return sql
    return None


FORBIDDEN = re.compile(r"\b(insert|update|delete|drop|alter|create|replace|"
                       r"attach|pragma)\b", re.I)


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
        cur = con.execute(sql)
        return cur.fetchall()
    finally:
        con.close()


def answer(question: str) -> str:
    sql = translate(question)
    if sql is None:
        return "I could not turn that into a query. Try 'how many orders'."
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
    # Telegram wiring kept short on purpose; the demo path above is the point.
    from telegram.ext import ApplicationBuilder, MessageHandler, filters

    async def on_message(update, _ctx):
        await update.message.reply_text(answer(update.message.text or ""))

    app = ApplicationBuilder().token(token).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
