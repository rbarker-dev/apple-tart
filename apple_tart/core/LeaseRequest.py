class LeaseRequest:
    def __init__(self, host, ttl):
        self.host = host
        self.ttl = ttl

    @property
    def host(self):
        return self._host

    @host.setter
    def host(self, value):
        self._host = value

    @property
    def ttl(self):
        return self._ttl

    @ttl.setter
    def ttl(self, value):
        self._ttl = value
