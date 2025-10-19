class Book:
    def __init__(self, isbn, title, author, copies, available=None):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.copies = copies
        self.available = available if available is not None else copies