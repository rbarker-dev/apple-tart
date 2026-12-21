from datetime import datetime


class Clock:
    def __init__(self):
        self._initialization_time = datetime.now()

    @property
    def initialization_time(self) -> datetime:
        return self._initialization_time

    @initialization_time.setter
    def initialization_time(self, value: datetime):
        self._initialization_time = value

    @property
    def now(self) -> datetime:
        return datetime.now()

    # seconds and minutes provide enough time
    @property
    def elapsed_time(self) -> float:
        return (datetime.now() - self._initialization_time).total_seconds()

    @property
    def elapsed_time_minutes(self) -> float:
        return self.elapsed_time / 60
