from datetime import datetime
class Loan:
    def __init__(self, book_isbn, member_id):
        self.book_isbn = book_isbn
        self.member_id = member_id
        self.loan_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.return_date = None