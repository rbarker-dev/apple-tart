from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Self

from apple_tart.core.errors import LeaseError
from apple_tart.core.IDs import LeaseID
from apple_tart.core.LeaseState import TERMINAL, LeaseState

# Max TTL for a Lease is 2 weeks
MAX_TTL: timedelta = timedelta(days=14)


# Lease represents a time-bound allocation of a resource slot.
@dataclass
class Lease:
    id: LeaseID
    host_id: int
    slot_id: int
    token: int
    idempotency_key: str
    state: LeaseState
    created_at: datetime
    updated_at: datetime
    expires_at: datetime
    max_expires_date: datetime

    @classmethod
    def grant(
        cls,
        *,
        id: LeaseID,
        host_id: int,
        slot_id: int,
        token: int,
        idempotency_key: str,
        state: LeaseState,
        create_time: datetime,
        ttl: timedelta,
    ) -> Self:
        """
        Grant a new lease with the specified parameters and TTL.

        Args:
            id: LeaseID of the lease.
            host_id: ID of the host.
            slot_id: ID of the resource slot.
            token: Token associated with the lease.
            idempotency_key: Idempotency key for the lease.
            state: Initial state of the lease.
            create_time: Creation time of the lease.
            ttl: Time-to-live for the lease.

        Returns:
            Lease: The newly granted lease.

        Raises:
            LeaseError: If TTL exceeds the maximum allowed value.
        """
        if ttl > MAX_TTL:
            raise LeaseError("TTL exceeds maximum allowed value")

        created_at = create_time
        updated_at = create_time
        expires_at = create_time + ttl
        max_expires_date = create_time + MAX_TTL

        return cls(
            id=id,
            host_id=host_id,
            slot_id=slot_id,
            token=token,
            idempotency_key=idempotency_key,
            state=state,
            created_at=created_at,
            updated_at=updated_at,
            expires_at=expires_at,
            max_expires_date=max_expires_date,
        )

    def renew(self, now: datetime, ttl: timedelta) -> None:
        """
        Renew the lease by extending its TTL.

        Summary:
            Renewal respects the maximum allowed expiration date.

        Args:
            now: Current time for the renewal operation.
            ttl: Time-to-live for the renewal.

        Raises:
            LeaseError: If TTL exceeds the maximum allowed value or is non-positive.
                        Also raised if the renewal would extend beyond
                        the maximum allowed expiration date.
        """

        # Ensure the TTL is positive and does not exceed the maximum allowed value
        if ttl > MAX_TTL or ttl <= timedelta(0):
            raise LeaseError("TTL exceeds maximum allowed value or is non-positive")

        # Ensure that the new expiration does not exceed the
        # maximum allowed expiration date
        if self.expires_at + ttl > self.max_expires_date:
            raise LeaseError(
                f"TTL exceeds maximum allowed value: {self.max_expires_date}"
            )

        # Ensure that the lease is not in a terminal state before renewing
        if self.get_state() in TERMINAL:
            raise LeaseError("Cannot renew a terminal lease")

        # Update the expiration and updated timestamps for the lease
        self.expires_at = self.expires_at + ttl
        self.updated_at = now

    def release(self, now: datetime) -> None:
        """
        Release the lease immediately.

        Summary:
            Marks the lease as released and updates timestamps accordingly.
            Updates the lease state to RELEASED and sets the expiration time to now.

        Args:
            now: Current time for the release operation.

        Returns:
            None
        """
        if self.get_state() in TERMINAL:
            raise LeaseError("Cannot release a terminal lease")

        # If the lease should expire, expire it instead.

        if self.should_expire(now):
            try:
                self.expire(now)
            except LeaseError as e:
                raise LeaseError("Failed to expire lease") from e
        else:
            self.state = LeaseState.RELEASED
            self.updated_at = now

    def expire(self, now: datetime) -> None:
        """
        Expire the lease immediately.

        Summary:
            Expire the lease immediately, marking it as expired and updating timestamps.

        Args:
            now: Current time for the expiration operation.

        Returns:
            None
        """
        if self.get_state() in TERMINAL:
            raise LeaseError("Cannot expire a terminal lease")
        self.state = LeaseState.EXPIRED
        self.updated_at = now

    def activate(self, now: datetime) -> None:
        """
        Activate the lease immediately.

        Summary:
            Marks the lease as active and updates timestamps.

        Args:
            now: Current time for the activation operation.

        Returns:
            None
        """
        if self.get_state() in TERMINAL:
            raise LeaseError("Cannot activate a terminal lease")
        if now >= self.expires_at:
            if self.should_expire(now):
                raise LeaseError("Cannot activate an expired lease")
        self.state = LeaseState.ACTIVE
        self.updated_at = now

    def get_state(self) -> LeaseState:
        """
        Get the current state of the lease.

        Returns:
            LeaseState: The current state of the lease.
        """
        return self.state

    def should_expire(self, now: datetime) -> bool:
        """
        Check if the lease should expire based on the current time.

        Args:
            now: Current time for the expiration check.

        Returns:
            bool: True if the lease should expire, False otherwise.
        """
        if self.get_state() in TERMINAL:
            return False
        return now >= self.expires_at
