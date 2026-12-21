from datetime import datetime, timedelta

from .Clock import Clock
from .Host import Host


class Lease:
    MAX_TTL: timedelta = timedelta(days=14)  # Maximum allowed time-to-live for a lease

    def __init__(self, host: Host, clock: Clock, ttl: timedelta):
        self.host = host
        self.clock = clock if clock is not None else Clock()
        self.ttl = ttl
        self.expiration = self.clock.now + ttl
        self.created_at = clock.now

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @created_at.setter
    def created_at(self, value: datetime):
        self._created_at = value

    @property
    def host(self) -> Host:
        return self._host

    @host.setter
    def host(self, value: Host):
        self._host = value

    @property
    def clock(self) -> Clock:
        return self._clock

    @clock.setter
    def clock(self, value: Clock):
        self._clock = value

    @property
    def ttl(self) -> timedelta:
        return self._ttl

    # Setter for the TTL property with validation against MAX_TTL and maximum
    # allowed expiration time.
    @ttl.setter
    def ttl(self, value: timedelta):
        # Raise an error if the TTL exceeds the maximum allowed TTL.
        if value > self.MAX_TTL:
            raise ValueError(f"TTL cannot exceed {self.MAX_TTL}")

        # Raise an error if the TTL would extend beyond the maximum allowed
        # expiration time.
        if self.created_at + value > self.clock.now + self.MAX_TTL:
            raise ValueError(
                "TTL cannot extend beyond the maximum allowed expiration time."
            )

        # Set the TTL and update the expiration time accordingly.
        self._ttl = value
        self.expiration = self._clock.now + self._ttl

    @property
    def expiration(self) -> datetime:
        return self._expiration

    @expiration.setter
    def expiration(self, value: datetime):
        if value > self.clock.initialization_time + self.MAX_TTL:
            raise ValueError(
                "Expiration cannot exceed maximum allowed expiration time."
            )
        self._expiration = value

    @property
    def expired(self) -> bool:
        return self.clock.now >= self.expiration

    @expired.setter
    def expired(self, value: bool):
        if value:
            self.expiration = self.clock.now
            self._expired = True

        # Once a lease expires it can never expire again.
        else:
            if hasattr(self, "_expired") and self._expired:
                raise ValueError("Cannot un-expire an already expired lease.")
            self._expired = False
