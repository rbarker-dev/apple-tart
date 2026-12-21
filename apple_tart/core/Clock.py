from datetime import datetime


class Clock:
    def __init__(self):
        pass

    @property
    def now(self) -> datetime:
        return datetime.now()
