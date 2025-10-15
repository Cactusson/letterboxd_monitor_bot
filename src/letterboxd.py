import feedparser


class DoesNotExistOnLetterboxd(Exception):
    def __init__(self, message="The user with this name does not exist on Letterboxd."):
        self.message = message
        super().__init__(self.message)


def get_logs(url):
    if "letterboxd.com" not in url:
        url = f"https://letterboxd.com/{url}/"
    feed = feedparser.parse(url + "rss/")
    if not feed.entries:
        raise DoesNotExistOnLetterboxd
    logs = [
        (entry.id.split("-")[-1], entry.title, entry.link)
        for entry in feed.entries
        if entry.id.split("-")[1] in ["watch", "review"]
    ]
    return logs
