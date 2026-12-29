from models.media import Movie, WebShow, Song

class MediaFactory:
    TYPES = {"movie": Movie, "web-show": WebShow, "song": Song}

    @classmethod
    def create(cls, media_type, title, year=None):
        try:
            return cls.TYPES[media_type.lower()](title, year)
        except KeyError:
            raise ValueError("Type must be movie, web-show, or song")
