import argparse, sys
from .ingest_openmeteo import ingest_weather
from .ingest_news import ingest_news
from .summarize_remote import summarize_text
from .db import SessionLocal, Article

def cmd_ingest_weather(a): ingest_weather(a.lat, a.lon, timezone="auto")
def cmd_ingest_news(a): ingest_news()
def cmd_summarize_text(a): print(summarize_text(a.text))

def cmd_summarize_latest_news(a):
    s = SessionLocal()
    try:
        art = s.query(Article).order_by(Article.published_at.desc().nullslast()).first()
        if not art:
            print("No articles. Run: python -m client.cli ingest-news"); return
        print("TITLE:", art.title)
        text = (art.summary_raw or art.title)
        print("\nAI SUMMARY:\n", summarize_text(text))
    finally:
        s.close()

def main(argv=None):
    p = argparse.ArgumentParser("climatewise-cli (client)")
    sp = p.add_subparsers(dest="cmd")

    w = sp.add_parser("ingest-weather"); w.add_argument("--lat", type=float, required=True); w.add_argument("--lon", type=float, required=True); w.set_defaults(func=cmd_ingest_weather)
    n = sp.add_parser("ingest-news");    n.set_defaults(func=cmd_ingest_news)
    s = sp.add_parser("summarize-text"); s.add_argument("--text", required=True); s.set_defaults(func=cmd_summarize_text)
    ln = sp.add_parser("summarize-latest-news"); ln.set_defaults(func=cmd_summarize_latest_news)

    a = p.parse_args(argv)
    if not hasattr(a, "func"): p.print_help(); return 1
    return a.func(a)

if __name__ == "__main__":
    sys.exit(main())
