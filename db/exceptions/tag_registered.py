class TagRegistered(Exception):
    def __init__(self):
        super().__init__("Tag already registered")