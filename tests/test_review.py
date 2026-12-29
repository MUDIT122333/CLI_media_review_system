from services.auth import register
from factories.media_factory import MediaFactory
from repositories.data import create_media
from services.reviews import ReviewService

def test_review_submission(test_db):
    user_id = register("Asha", "asha@example.com", "Password123")
    media_id = create_media(MediaFactory.create("movie", "Inception", 2010))
    review_id = ReviewService().submit(user_id, media_id, 9.0, "Excellent")
    assert review_id > 0

