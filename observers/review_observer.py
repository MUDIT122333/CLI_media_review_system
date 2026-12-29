from repositories.data import notify_subscribers

class ReviewObserver:
    def update(self, review_id, media_id, reviewer_id, title):
        notify_subscribers(review_id, media_id, reviewer_id, title)

class ReviewSubject:
    def __init__(self):
        self.observers = []
    def attach(self, observer):
        self.observers.append(observer)
    def notify(self, *event):
        for observer in self.observers:
            observer.update(*event)
