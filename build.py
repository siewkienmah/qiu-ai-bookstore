"""build.py: generates the QIU AI Bookstore website and its data feed from store.json.

Usage:  python build.py
The lecturer's publish tool writes store.json and runs this script. Do not edit the generated files by hand.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOPICS = ["Python Programming", "Search and Optimisation", "Logic and Knowledge",
          "Machine Learning", "AI Ethics"]
CSS = """
body{font-family:Arial,Helvetica,sans-serif;margin:0;color:#1d2433;background:#f6f7fb}
header{background:#14306b;color:#fff;padding:18px 32px}header a{color:#fff;text-decoration:none}
main{max-width:980px;margin:24px auto;padding:0 24px}
table{border-collapse:collapse;width:100%;background:#fff}
th,td{border-bottom:1px solid #dde2ee;padding:10px;text-align:left;vertical-align:top}
th{background:#e8edf8}.out{color:#a33}.in{color:#1b7a3a}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.card{background:#fff;border:1px solid #dde2ee;border-radius:8px;padding:16px}
footer{color:#5b647a;font-size:13px;max-width:980px;margin:24px auto;padding:0 24px}
"""


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def page(title: str, body: str, depth: int) -> str:
    up = "../" * depth
    return (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)} | QIU AI Bookstore</title><link rel='stylesheet' href='{up}style.css'></head><body>"
            f"<header><a href='{up}index.html'><strong>QIU AI Bookstore</strong></a> &middot; course practice store for BCS2143 Artificial Intelligence</header>"
            f"<main>{body}</main><footer>A fictional store for teaching. Titles, authors and prices are invented. "
            f"Machine-readable data: <a href='{up}feed/latest.json'>feed/latest.json</a></footer></body></html>")


def stars(n: int) -> str:
    return "&#9733;" * n + "&#9734;" * (5 - n)


def encode_feed(store: dict) -> dict:
    books = store["books"]
    if store["format_version"] == 1:
        return {"observed_at": store["observed_at"], "books": books}
    return {"schema_version": 2, "observed_at": store["observed_at"],
            "store": {"name": "QIU AI Bookstore", "items": [
                {"title": b["title"], "author": b["author"], "topic": b["topic"],
                 "price": {"amount": b["price_myr"], "currency": "MYR"}, "rating": b["rating"],
                 "availability": "in_stock" if b["in_stock"] else "out_of_stock", "url": b["url"]}
                for b in books]}}


def main():
    store = json.loads((ROOT / "store.json").read_text(encoding="utf-8"))
    books = store["books"]
    for d in ("topics", "books", "feed"):
        (ROOT / d).mkdir(exist_ok=True)
        for f in (ROOT / d).glob("*.html"):
            f.unlink()
    (ROOT / "style.css").write_text(CSS, encoding="utf-8")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")

    cards = "".join(
        f"<div class='card'><h3><a href='topics/{slug(t)}.html'>{html.escape(t)}</a></h3>"
        f"<p>{sum(1 for b in books if b['topic'] == t)} books listed</p></div>" for t in TOPICS)
    (ROOT / "index.html").write_text(page("Home",
        f"<h1>Browse by topic</h1><div class='cards'>{cards}</div>"
        f"<p>Store data last updated: {html.escape(store['observed_at'])}</p>", 0), encoding="utf-8")

    for t in TOPICS:
        rows = "".join(
            f"<tr><td><a href='../books/{slug(b['title'])}.html'>{html.escape(b['title'])}</a></td>"
            f"<td>{html.escape(b['author'])}</td><td>RM {b['price_myr']:.2f}</td><td>{stars(b['rating'])}</td>"
            f"<td class='{'in' if b['in_stock'] else 'out'}'>{'In stock' if b['in_stock'] else 'Out of stock'}</td></tr>"
            for b in sorted((b for b in books if b["topic"] == t), key=lambda b: b["title"]))
        (ROOT / "topics" / f"{slug(t)}.html").write_text(page(t,
            f"<h1>{html.escape(t)}</h1><table><tr><th>Title</th><th>Author</th><th>Price</th><th>Rating</th><th>Stock</th></tr>{rows}</table>", 1),
            encoding="utf-8")

    for b in books:
        (ROOT / "books" / f"{slug(b['title'])}.html").write_text(page(b["title"],
            f"<h1>{html.escape(b['title'])}</h1><p>by {html.escape(b['author'])}</p>"
            f"<table><tr><th>Topic</th><td>{html.escape(b['topic'])}</td></tr>"
            f"<tr><th>Price</th><td>RM {b['price_myr']:.2f}</td></tr><tr><th>Rating</th><td>{stars(b['rating'])} ({b['rating']}/5)</td></tr>"
            f"<tr><th>Stock</th><td>{'In stock' if b['in_stock'] else 'Out of stock'}</td></tr></table>", 1), encoding="utf-8")

    (ROOT / "feed" / "latest.json").write_text(json.dumps(encode_feed(store), indent=2), encoding="utf-8")
    print(f"Built {len(books)} books, feed format v{store['format_version']}, observed_at {store['observed_at']}")


if __name__ == "__main__":
    main()
