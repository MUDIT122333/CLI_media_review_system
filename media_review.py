import argparse
from database.connection import initialize_database
from factories.media_factory import MediaFactory
from repositories.data import (create_media, list_media, search_media, top_rated,
                               recommendations, subscribe, get_notifications)
from services.auth import register, login, current_user_id
from services.reviews import ReviewService
from concurrency.bulk import read_csv, submit_bulk

def show(rows):
    print_table(rows)

def print_table(rows):
    rows = [dict(row) for row in rows]
    if not rows:
        print("No records found.")
        return

    headers = list(rows[0])
    widths = [max(len(h), *(len(str(r[h])) for r in rows)) for h in headers]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def show(values):
        print("| " + " | ".join(str(v).ljust(w) for v, w in zip(values, widths)) + " |")

    print(line)
    show(headers)
    print(line)
    for r in rows:
        show(r[h] for h in headers)
    print(line)

def main():
    p = argparse.ArgumentParser(description="CLI Media Review System")
    p.add_argument("--init-db", action="store_true")
    p.add_argument("--add-user", nargs=2, metavar=("USERNAME","EMAIL"))
    p.add_argument("--login", type=int, metavar="USER_ID")
    p.add_argument("--password")
    p.add_argument("--add-media", nargs=3, metavar=("TITLE","TYPE","YEAR"))
    p.add_argument("--list", action="store_true")
    p.add_argument("--review", nargs=3, metavar=("MEDIA_ID","RATING","COMMENT"))
    p.add_argument("--bulk-review", metavar="FILE")
    p.add_argument("--search", metavar="TITLE")
    p.add_argument("--top-rated", action="store_true")
    p.add_argument("--recommend", type=int, metavar="USER_ID")
    p.add_argument("--subscribe", type=int, metavar="MEDIA_ID")
    p.add_argument("--notification", type=int, metavar="MEDIA_ID")
    args = p.parse_args()
    initialize_database()

    if args.init_db:
        print("Database initialized.")
    elif args.add_user:
        if not args.password: p.error("--add-user requires --password")
        print(f"Created user #{register(*args.add_user, args.password)}")
    elif args.login is not None:
        if not args.password: p.error("--login requires --password")
        user = login(args.login, args.password)
        print(f"Logged in as {user['username']} (#{user['id']})")
    elif args.add_media:
        title, kind, year = args.add_media
        kind = kind.lower().replace("_", "-")
        media = MediaFactory.create(kind, title, int(year))
        # object.__setattr__(media, "media_type", kind)
        print(f"Created media #{create_media(media)}")
    elif args.list:
        show(list_media())
    elif args.review:
        uid = current_user_id()
        mid, rating, comment = args.review
        print(f"Review saved #{ReviewService().submit(uid, int(mid), float(rating), comment)}")
    elif args.bulk_review:
        uid = current_user_id()
        rows = read_csv(args.bulk_review)
        results = submit_bulk(uid, rows, ReviewService())
        for result in results: print(result)
        print(f"Processed {len(results)} rows.")
    elif args.search:
        show(search_media(args.search))
    elif args.top_rated:
        show(top_rated())
    elif args.recommend is not None:
        show(recommendations(args.recommend))
    elif args.subscribe is not None:
        subscribe(current_user_id(), args.subscribe)
        print("Subscription saved.")
    elif args.notification is not None:
        show(get_notifications(current_user_id(), args.notification))
    else:
        p.print_help()

if __name__ == "__main__":
    main()
