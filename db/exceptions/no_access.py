class NoAccess(Exception):
    def __init__(self):
        super().__init__("No access to this tag")