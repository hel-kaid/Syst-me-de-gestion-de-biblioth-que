import uuid
class Member:
    def __init__(self, name, email, phone):
        self.name = name
        self.id = str(uuid.uuid4())[:5]
        self.email = email
        self.phone = phone