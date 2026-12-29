from database.connection import get_connection

def create_user(username, email, password_hash):
    with get_connection() as db:
        cur = db.execute(
            "INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",
            (username, email, password_hash))
        return cur.lastrowid

def user_by_id(user_id):
    with get_connection() as db:
        return db.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()

def create_media(media):
    with get_connection() as db:
        kind = "web-show" if type(media).__name__=="WebShow" else media.media_type 
        cur = db.execute(
            "INSERT INTO media(title,media_type,release_year) VALUES(?,?,?)",
            (media.title, "web_show" if type(media).__name__ == "WebShow" else media.media_type, media.release_year))
        return cur.lastrowid

def list_media():
    with get_connection() as db:
        return db.execute("SELECT * FROM media ORDER BY id").fetchall()

def search_media(title):
    with get_connection() as db:
        return db.execute("SELECT * FROM media WHERE title LIKE ? ORDER BY title",
                          (f"%{title}%",)).fetchall()

def add_review(user_id, media_id, rating, comment):
    with get_connection() as db:
        cur = db.execute(
            "INSERT INTO reviews(user_id,media_id,rating,comment) VALUES(?,?,?,?)",
            (user_id, media_id, rating, comment))
        return cur.lastrowid

def reviews_for_media(media_id):
    with get_connection() as db:
        return db.execute("""
          SELECT r.id,r.media_id,r.user_id,u.username,r.rating,r.comment,r.created_at
          FROM reviews r JOIN users u ON u.id=r.user_id
          WHERE r.media_id=? ORDER BY r.created_at DESC,r.id DESC
        """, (media_id,)).fetchall()

def top_rated(limit=10):
    with get_connection() as db:
        return db.execute("""
          SELECT m.id,m.title,m.media_type,AVG(r.rating) average_rating,
                 COUNT(r.id) review_count
          FROM media m JOIN reviews r ON r.media_id=m.id
          GROUP BY m.id ORDER BY average_rating DESC,review_count DESC LIMIT ?
        """, (limit,)).fetchall()

def recommendations(user_id, limit=10):
    with get_connection() as db:
        return db.execute("""
          SELECT m.id,m.title,m.media_type,AVG(r.rating) average_rating,
                 COUNT(r.id) review_count
          FROM media m JOIN reviews r ON r.media_id=m.id
          WHERE m.id NOT IN (SELECT media_id FROM reviews WHERE user_id=?)
          GROUP BY m.id ORDER BY average_rating DESC,review_count DESC LIMIT ?
        """, (user_id, limit)).fetchall()

def subscribe(user_id, media_id):
    with get_connection() as db:
        db.execute("INSERT OR IGNORE INTO subscriptions VALUES(?,?)",
                   (user_id, media_id))

def notify_subscribers(review_id, media_id, reviewer_id, title):
    with get_connection() as db:
        users = db.execute(
            "SELECT user_id FROM subscriptions WHERE media_id=? AND user_id<>?",
            (media_id, reviewer_id)).fetchall()
        for item in users:
            db.execute("""
              INSERT OR IGNORE INTO notifications(user_id,media_id,review_id,message)
              VALUES(?,?,?,?)
            """, (item["user_id"], media_id, review_id,
                  f"A new review was added for {title}."))

def get_notifications(user_id, media_id):
    with get_connection() as db:
        rows = db.execute("""
          SELECT id,message,is_read,created_at FROM notifications
          WHERE user_id=? AND media_id=? ORDER BY id DESC
        """, (user_id, media_id)).fetchall()
        db.execute("UPDATE notifications SET is_read=1 WHERE user_id=? AND media_id=?",
                   (user_id, media_id))
        return rows

