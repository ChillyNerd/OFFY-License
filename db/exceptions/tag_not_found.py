class TagNotFound(Exception):
    def __init__(self):
        super().__init__("Tag not found")