from repositories.data import add_review, reviews_for_media
from repositories.data import user_by_id
from database.connection import get_connection
from observers.review_observer import ReviewSubject, ReviewObserver
from cache.redis_cache import ReviewCache

class ReviewService:
    def __init__(self):
        self.cache = ReviewCache()
        self.subject = ReviewSubject()
        self.subject.attach(ReviewObserver())

    def submit(self, user_id, media_id, rating, comment):
        if not 0 <= rating <= 10: raise ValueError("Rating must be between 0 and 10")
        if not comment.strip(): raise ValueError("Comment cannot be empty")
        with get_connection() as db:
            media = db.execute("SELECT title FROM media WHERE id=?", (media_id,)).fetchone()
        if not media: raise ValueError(f"Media ID {media_id} does not exist")
        if not user_by_id(user_id): raise ValueError(f"User ID {user_id} does not exist")
        review_id = add_review(user_id, media_id, rating, comment.strip())
        self.cache.invalidate(media_id)
        self.subject.notify(review_id, media_id, user_id, media["title"])
        return review_id

    def list_for_media(self, media_id):
        cached = self.cache.get(media_id)
        if cached is not None: return cached
        rows = [dict(row) for row in reviews_for_media(media_id)]
        self.cache.set(media_id, rows)
        return rows
