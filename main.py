import argparse
import sqlite3
import uuid

from langgraph.checkpoint.sqlite import SqliteSaver

from triage import db
from triage.graph import build_graph


def main():
    p = argparse.ArgumentParser()
    p.add_argument("message", nargs="?")
    p.add_argument("--customer", default="C001")
    p.add_argument("--thread", default=None, help="inquiry id (one per inquiry)")
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    if args.resume and not args.thread:
        p.error("--resume needs --thread")
    if not args.resume and not args.message:
        p.error("give a message, or use --resume")

    db.init_db()
    thread = args.thread or uuid.uuid4().hex[:8]
    conn = sqlite3.connect("data/checkpoints.db", check_same_thread=False)
    app = build_graph(SqliteSaver(conn))
    config = {"configurable": {"thread_id": thread}, "recursion_limit": 40}

    if args.resume:
        payload = None                        # continue from the last checkpoint
    elif app.get_state(config).values:
        p.error(f"thread {thread} already exists; use --resume or a new id")
    else:
        payload = {"inquiry_id": thread, "customer_id": args.customer, "message": args.message}

    print("thread:", thread)
    for update in app.stream(payload, config, stream_mode="updates",
                             durability="sync"):   # saved before moving on
        print("  node:", *update)             # the execution path
    s = app.get_state(config).values
    print("category:", s["category"], "| all:", s["categories"], "| urgency:", s["urgency"])
    print("action:", s["action"])
    print("response:", s["response"])


if __name__ == "__main__":
    main()