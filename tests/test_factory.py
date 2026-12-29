import pytest
from factories.media_factory import MediaFactory

def test_factory_movie():
    assert MediaFactory.create("movie", "Inception", 2010).media_type == "movie"

def test_factory_invalid():
    with pytest.raises(ValueError):
        MediaFactory.create("podcast", "X")
