class NoAvailableTag(Exception):
    def __init__(self):
        super().__init__("No available tag")