class Host:
    def __init__(self, name: str):
        self.id = name

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value: str):
        self._id = value
