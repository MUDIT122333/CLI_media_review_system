from dataclasses import dataclass

@dataclass(frozen=True)
class Media:
    title: str
    release_year: int | None = None
    @property
    def media_type(self):
        raise NotImplementedError

@dataclass(frozen=True)
class Movie(Media):
    @property
    def media_type(self): return "movie"

@dataclass(frozen=True)
class WebShow(Media):
    @property
    def media_type(self): return "web-show"

@dataclass(frozen=True)
class Song(Media):
    @property
    def media_type(self): return "song"
