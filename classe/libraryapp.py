import tkinter as tk
from tkinter import ttk, messagebox
import re
from PIL import Image, ImageTk
from datetime import datetime
from playsound import playsound


from classe.focueEntry import FocusEntry
from classe.book import Book
from classe.loan import Loan
from classe.member import Member
from classe.login import Login


import threading
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import MaxNLocator
import numpy as np
from scipy.interpolate import make_interp_spline
import mplcursors





class LibraryApp:

    def __init__(self, root):
        self.root = root
        self.root.geometry("1920x1080")
        self.root.title("Library App")
        
        self.books = []
        self.members = []
        self.loans = []

        self.dashboard_chart_canvas = None

        self.SIDEBAR_COLOR = "#3b4cca"
        self.CARD_BG = "#ffffff"
        self.MAIN_BG = "#f5f5f5"

        Login(self.root, self.setup_ui)
        # self.setup_ui()
        
    def setup_ui(self):
        # Main frames
        self.main_area = tk.Frame(self.root, bg=self.MAIN_BG)
        self.main_area.pack(fill="both", expand=True)
        
        # Sidebar
        self.sidebar = tk.Frame(self.main_area, bg="#2f4fff", width=180)
        self.sidebar.pack(side="left", fill="y")
        
        # Content area
        self.content_area = tk.Frame(self.main_area, bg=self.MAIN_BG)
        self.content_area.pack(side="right", fill="both", expand=True)
        
        # Pages
        self.create_pages()
        self.create_sidebar()
        self.create_dashboard()
        self.create_books_page()
        self.create_members_page()
        self.create_returns_page()
        self.show_page(self.dashboard_page)

    #toute les pages
    def create_pages(self):
        self.dashboard_page = tk.Frame(self.content_area, bg=self.MAIN_BG)
        self.books_page = tk.Frame(self.content_area, bg=self.MAIN_BG)
        self.members_page = tk.Frame(self.content_area, bg=self.MAIN_BG)
        self.returns_page = tk.Frame(self.content_area, bg=self.MAIN_BG)
        
        for page in (self.dashboard_page, self.books_page, 
                    self.members_page, self.returns_page):
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def create_sidebar(self):
        menu_items = [
            ("📰", "Dashboard", lambda: self.show_page(self.dashboard_page)),
            ("📚", "Books", lambda: self.show_page(self.books_page)),
            ("👥", "Members", lambda: self.show_page(self.members_page)),
            ("🔁", "Returns/Loans", lambda: self.show_page(self.returns_page))
        ]
        
        for icon, text, action in menu_items:
            btn = tk.Button(self.sidebar, text=f"{icon}  {text}", font=("Segoe UI", 11),
                        fg="white", bg="#2f4fff", bd=0, anchor="w", padx=20, pady=10,
                        activebackground="#3f5fff", command=action)
            btn.pack(fill="x")
    
    #les catres
    def create_card(self, parent, img_path, title, number, command):
        card = tk.Frame(parent, bg=self.CARD_BG, width=200, height=90, 
                    highlightthickness=1, highlightbackground="#ddd")
        card.pack_propagate(False)
    
        # def on_click(event):
        #     command()
    
        # card.bind("<Button-1>", on_click)
    
        try:
            img = Image.open(img_path)
            img = img.resize((30, 30))
            photo = ImageTk.PhotoImage(img)
            img_lbl = tk.Label(card, image=photo, bg=self.CARD_BG)
            img_lbl.image = photo
            img_lbl.pack(pady=5)
            # img_lbl.bind("<Button-1>", on_click)
        except:
            pass
        
        tk.Label(card, text=title, font=("Arial", 10), bg=self.CARD_BG).pack()
        number_label = tk.Label(card, text=number, font=("Arial", 14, "bold"), bg=self.CARD_BG)
        number_label.pack()
        return card, number_label
    

    def update_dashboard_chart(self):
        if self.dashboard_chart_canvas:
            self.dashboard_chart_canvas.get_tk_widget().destroy()

        total_books = max(0, len(self.books))
        total_members = max(0, len(self.members))
        total_loans = max(0,len(self.loans))
        total_returns = max(0, len([loan for loan in self.loans if loan.return_date is not None]))

        labels = ['Books', 'Loans', 'Members', 'Returns']
        values = [total_books, total_loans, total_members, total_returns]

        x = np.arange(len(labels))
        y = np.array(values)

        x_smooth = np.linspace(x.min(), x.max(), 300)
        spline = make_interp_spline(x, y, k=2)
        y_smooth = spline(x_smooth)

        fig, ax = plt.subplots(figsize=(30, 3), dpi=100)

        # Curve line
        ax.plot(x_smooth, y_smooth, color='#3498db', linewidth=2.5)

        # Gradient-like fill
        ax.fill_between(x_smooth, y_smooth, color='#3498db', alpha=0.1)

        # Glow effect behind points
        for xi, yi in zip(x, y):
            for size, alpha in zip([200, 300], [0.06, 0.03]):
                ax.scatter(xi, yi, s=size, color='#3498db', alpha=alpha, zorder=1)

        # Main data points
        main_scatter = ax.scatter(x, y, color='#3498db', edgecolors='#ffffff', s=80, zorder=5, linewidth=2)

        # Text above each dot
        for i, v in enumerate(values):
            ax.text(i, v + 0.6, str(v), ha='center', color='#3498db', fontweight='bold', fontsize=9,
                    bbox=dict(boxstyle='round,pad=0.3', fc='white', ec='#3498db', lw=1))

        # Tooltip
        cursor = mplcursors.cursor(main_scatter, hover=True)
        def customize_annotation(sel):
            sel.annotation.set_text(f"{labels[sel.index]}: {values[sel.index]}")
            sel.annotation.set_bbox(dict(boxstyle='round,pad=0.3', fc='lightyellow', ec='black', alpha=0.92))
            sel.annotation.arrow_patch.set_visible(False)
            sel.annotation.set_ha('center')
            sel.annotation.xy = (sel.target[0], sel.target[1] + 0.5)

        cursor.connect("add", customize_annotation)

        # Axis settings
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=10, fontweight='bold', color='#2d3436')
        max_value = max(values)
        ax.set_ylim(0, max(5, max_value + 2))
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))

        # Clean axes
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_alpha(0.2)
        ax.spines['bottom'].set_alpha(0.2)
        ax.grid(axis='y', linestyle='--', alpha=0.12)

        # Backgrounds
        fig.patch.set_facecolor(self.MAIN_BG)
        ax.set_facecolor('#ffffff')

        # Render in Tkinter
        self.dashboard_chart_canvas = FigureCanvasTkAgg(fig, master=self.dashboard_chart_frame)
        self.dashboard_chart_canvas.draw()
        self.dashboard_chart_canvas.get_tk_widget().pack()
        plt.close(fig)



    #pages dashbord
    def create_dashboard(self):
        tk.Label(self.dashboard_page, text="Welcome to the Dashboard", 
            font=("Arial", 20, "bold"), bg=self.MAIN_BG).pack(anchor="nw", padx=20, pady=10)
        tk.Label(self.dashboard_page, text="Admin / Dashboard", 
            font=("Arial", 10), bg=self.MAIN_BG, fg="gray").pack(anchor="nw", padx=20)
        
        cards_frame = tk.Frame(self.dashboard_page, bg=self.MAIN_BG)
        cards_frame.pack(pady=20)
    
        users_img = r"C:\Users\HP\cours\.vscode\hh\act\POO\images\users.jpeg"
        books_img = r"C:\Users\HP\cours\.vscode\hh\act\POO\images\books.jpeg"
        members_img = r"C:\Users\HP\cours\.vscode\hh\act\POO\images\membres.png"
        returns_img = r"C:\Users\HP\cours\.vscode\hh\act\POO\images\return.jpeg"

        books_card, self.books_count_label = self.create_card(cards_frame, users_img, "users","1", lambda: self.show_page(self.dashboard_page))
        books_card.grid(row=0, column=0, padx=10)
        books_card, self.books_count_label = self.create_card(cards_frame, books_img, "Books Count", str(len(self.books)), lambda: self.show_page(self.books_page))
        books_card.grid(row=0, column=1, padx=10)
        members_card, self.members_count_label = self.create_card(cards_frame, members_img, "Members Count", str(len(self.members)), lambda: self.show_page(self.members_page))
        members_card.grid(row=0, column=2, padx=10)

        returns_card, self.returns_count_label = self.create_card(cards_frame, returns_img, "Returns", "0", lambda: self.show_page(self.returns_page))
        returns_card.grid(row=0, column=3, padx=10)
        stats_frame = tk.Frame(self.dashboard_page, bg=self.MAIN_BG)
        stats_frame.pack(pady=10)
        self.dashboard_chart_frame = tk.Frame(self.dashboard_page, bg=self.MAIN_BG)
        self.dashboard_chart_frame.pack(pady=10)

        self.update_dashboard_chart()

        # try:
        #     report_image = Image.open(r"C:\Users\HP\cours\.vscode\hh\act\POO\images\Screenshot 2025-05-08 005141.png")
        #     report_image = report_image.resize((1250, 300))
        #     self.report_photo = ImageTk.PhotoImage(report_image)
        #     report_label = tk.Label(self.dashboard_page, image=self.report_photo, bg=self.MAIN_BG)
        #     report_label.pack(pady=10)
        # except Exception as e:
        #     print("Error loading report image:", e)
    
    #counts dyal les carte
    def update_dashboard_counts(self):
        self.books_count_label.config(text=str(len(self.books)))
        self.members_count_label.config(text=str(len(self.members)))
        returns_count = sum(1 for loan in self.loans if loan.return_date is not None)
        self.returns_count_label.config(text=str(returns_count))

    #placeholcder dyal formulaire
    def add_placeholder(self, custom_entry, placeholder_text):
        entry = custom_entry.entry
        entry.insert(0, placeholder_text)
        entry.config(fg='gray')
        def on_focus_in(event):
            if entry.get() == placeholder_text:
                entry.delete(0, tk.END)
                entry.config(fg='black')
        def on_focus_out(event):
            if not entry.get():
                entry.insert(0, placeholder_text)
                entry.config(fg='gray')
        entry.bind("<FocusIn>", on_focus_in, add='+')
        entry.bind("<FocusOut>", on_focus_out, add='+')



    #pages books
    def create_books_page(self):
        tk.Label(self.books_page, text="Books Management", 
                font=("Arial", 20, "bold"), bg=self.MAIN_BG).pack(anchor="nw", padx=20, pady=10)
        # Book form
        form_frame = tk.Frame(self.books_page, bg=self.MAIN_BG)
        form_frame.pack(fill="x", padx=20, pady=10)
        tk.Label(form_frame, text="Title:", font=("Segoe UI", 10, "bold"),bg=self.MAIN_BG).grid(row=0, column=0, sticky="e")
        self.title_entry = FocusEntry(form_frame)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        self.add_placeholder(self.title_entry, "Enter the book title...")
        tk.Label(form_frame, text="ISBN:",font=("Segoe UI", 10, "bold"), bg=self.MAIN_BG).grid(row=1, column=0, sticky="e")
        self.isbn_entry = FocusEntry(form_frame)
        self.isbn_entry.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        self.add_placeholder(self.isbn_entry, "Enter the ISBN...")
        tk.Label(form_frame, text="Author:",font=("Segoe UI", 10, "bold"), bg=self.MAIN_BG).grid(row=2, column=0, sticky="e")
        self.author_entry = FocusEntry(form_frame)
        self.author_entry.grid(row=2, column=1, padx=5, pady=5, sticky="ew")
        self.add_placeholder(self.author_entry, "Enter the author name...")
        tk.Label(form_frame, text="Copies:",font=("Segoe UI", 10, "bold"), bg=self.MAIN_BG).grid(row=3, column=0, sticky="e")
        self.copies_entry = FocusEntry(form_frame)
        self.copies_entry.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
        self.add_placeholder(self.copies_entry, "Enter the number of copies...")
        button_frame = tk.Frame(self.books_page, bg=self.MAIN_BG)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Add Book", bg="#27ae60", fg="white", font=("Segoe UI", 10, "bold"), padx=6, pady=3, command=self.add_book).pack(side="left", padx=5)
        tk.Button(button_frame, text="Update Book", bg="#e67e22", fg="white", font=("Segoe UI", 10, "bold"), padx=6, pady=3, command=self.update_book).pack(side="left", padx=5)
        tk.Button(button_frame, text="Delete Book", bg="#c0392b", fg="white", font=("Segoe UI", 10, "bold"), padx=6, pady=3, command=self.delete_book).pack(side="left", padx=5)
        tk.Button(button_frame, text="Clear", bg="#7f8c8d", fg="white", font=("Segoe UI", 10, "bold"), padx=6, pady=3, command=self.clear_book_form).pack(side="left", padx=5)
        # Books treeview
        tree_frame = tk.Frame(self.books_page, bg=self.MAIN_BG)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        columns = ("isbn", "title", "author", "copies", "available")
        self.books_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.books_tree.heading(col, text=col.capitalize())
            self.books_tree.column(col, width=100)
        style = ttk.Style()
        style.theme_use("clam")
        # Header style
        style.configure("Treeview.Heading",
            background="#2c3e50",
            foreground="white",
            font=("Helvetica", 11, "bold"),
            relief="raised",
            padding=(5, 5),
            anchor="center")
        # Row style
        style.configure("Treeview",
            font=("Segoe UI", 10),
            rowheight=25,
            background="white",
            foreground="black",
            fieldbackground="white")
        # Selection style
        style.map("Treeview",
            background=[("selected", "#347083")],
            foreground=[("selected", "white")])
        self.books_tree.pack(fill="both", expand=True)
        self.books_tree.bind("<<TreeviewSelect>>", self.on_book_select)
    
    #pages membres
    def create_members_page(self):
        tk.Label(self.members_page, text="Members Management", 
                font=("Arial", 20, "bold"), bg=self.MAIN_BG).pack(anchor="nw", padx=20, pady=10)
        # Member form
        form_frame = tk.Frame(self.members_page, bg=self.MAIN_BG)
        form_frame.pack(fill="x", padx=20, pady=10)
        tk.Label(form_frame, text="Name:", font=("Segoe UI", 10, "bold"),bg=self.MAIN_BG).grid(row=0, column=0, sticky="e")
        self.member_name_entry = FocusEntry(form_frame)
        self.member_name_entry.grid(row=0, column=1, padx=5, pady=5)
        self.add_placeholder(self.member_name_entry, "Enter the member name...")
        tk.Label(form_frame, text="Email:",font=("Segoe UI", 10, "bold"), bg=self.MAIN_BG).grid(row=1, column=0, sticky="e")
        self.member_email_entry = FocusEntry(form_frame)
        self.member_email_entry.grid(row=1, column=1, padx=5, pady=5)
        self.add_placeholder(self.member_email_entry, "name@gmail.com")
        tk.Label(form_frame, text="Phone:",font=("Segoe UI", 10, "bold"), bg=self.MAIN_BG).grid(row=2, column=0, sticky="e")
        self.member_phone_entry = FocusEntry(form_frame)
        self.member_phone_entry.grid(row=2, column=1, padx=5, pady=5)
        self.add_placeholder(self.member_phone_entry, "+212XXXXXXXXX")
        button_frame = tk.Frame(self.members_page, bg=self.MAIN_BG)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Add Member", bg="#27ae60", fg="white",font=("Segoe UI", 10,"bold"), padx=6, pady=3, command=self.add_member).pack(side="left", padx=3)
        tk.Button(button_frame, text="Update Member", bg="#e67e22", fg="white",font=("Segoe UI", 10,"bold"), padx=6, pady=3, command=self.update_member).pack(side="left", padx=3)
        tk.Button(button_frame, text="Delete Member", bg="#c0392b", fg="white",font=("Segoe UI", 10,"bold"), padx=6, pady=3, command=self.delete_member).pack(side="left", padx=3)
        tk.Button(button_frame, text="Clear", bg="#7f8c8d", fg="white",font=("Segoe UI", 10,"bold"), padx=6, pady=3, command=self.clear_member_form).pack(side="left", padx=3)
        # Members treeview
        tree_frame = tk.Frame(self.members_page, bg=self.MAIN_BG)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        columns = ("id", "name", "email", "phone")
        self.members_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",selectmode="browse")
        for col in columns:
            self.members_tree.heading(col, text=col.capitalize())
            self.members_tree.column(col, width=100)
        self.members_tree.pack(fill="both", expand=True)
        self.members_tree.bind("<<TreeviewSelect>>", self.on_member_select)
    
    #pages returns
    def create_returns_page(self):
        tk.Label(self.returns_page, text="Loans and Returns", 
                font=("Arial", 20, "bold"), bg=self.MAIN_BG).pack(anchor="nw", padx=20, pady=10)
        # Loan/Return form
        form_frame = tk.Frame(self.returns_page, bg=self.MAIN_BG)
        form_frame.pack(fill="x", padx=20, pady=10)
        tk.Label(form_frame, text="Book ISBN:", font=("Segoe UI", 10, "bold"),bg=self.MAIN_BG).grid(row=0, column=0, sticky="e")
        self.loan_isbn_entry = FocusEntry(form_frame)
        self.loan_isbn_entry.grid(row=0, column=1, padx=5, pady=5)
        self.add_placeholder(self.loan_isbn_entry, "Enter book ISBN...")
        tk.Label(form_frame, text="Select Member:", font=("Segoe UI", 10, "bold"), bg=self.MAIN_BG).grid(row=1, column=0, sticky="e")
        self.member_display_list = [f"{member.name} ({member.id[5]})" for member in self.members]
        self.member_id_map = {f"{member.name} ({member.id[:5]})": member.id for member in self.members}
        self.loan_member_combo = ttk.Combobox(form_frame, values=self.member_display_list, state="readonly")
        self.loan_member_combo.grid(row=1, column=1, padx=5, pady=5)
        self.loan_member_combo.set("Select a member...")
        button_frame = tk.Frame(self.returns_page, bg=self.MAIN_BG)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Loan Book", bg="#8e44ad", fg="white",font=("Segoe UI", 10,"bold"), padx=6, pady=3, command=self.loan_book).pack(side="left", padx=3)
        tk.Button(button_frame, text="Return Book", bg="#6e2c00", fg="white",font=("Segoe UI", 10,"bold"), padx=6, pady=3, command=self.return_book).pack(side="left", padx=3)
        # Loans treeview
        tree_frame = tk.Frame(self.returns_page, bg=self.MAIN_BG)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        columns = ("id", "book_isbn", "member_id", "loan_date", "return_date")
        self.loans_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        style = ttk.Style()
        style.theme_use("clam") 
        style.configure("TCombobox",
            fieldbackground="white",
            background="white",
            foreground="#2c3e50", 
            bordercolor="#8e44ad",
            padding=5,
            relief="flat",
            font=("Segoe UI", 10))
        for col in columns:
            self.loans_tree.heading(col, text=col.capitalize().replace("_", " "))
            self.loans_tree.column(col, width=100)
        self.loans_tree.pack(fill="both", expand=True)

    def show_page(self, page):
        page.tkraise()


    # Book methods 
    def add_book(self):
        title = self.title_entry.get()
        isbn = self.isbn_entry.get()
        author = self.author_entry.get()
        copies = self.copies_entry.get()
        
        if not all([title, isbn, author, copies]):
            messagebox.showerror("Error", "All fields must be filled")
            # play_sound_async(r"C:\Users\HP\cours\.vscode\hh\act\POO\audio\door-knock-175164.mp3")
            return
        try:
            isbn = int(isbn)
        except ValueError:
            messagebox.showerror("Error", "ISBN must be a number")
            return
        try:
            copies = int(copies)
        except ValueError:
            messagebox.showerror("Error", "copies must be a number")
            return
        try:
            copies = int(copies)
            if copies <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "copies must be a one available")
            return
        # Check if ISBN exists
        for book in self.books:
            if book.isbn == isbn:
                messagebox.showerror("Error", "A book with this ISBN already exists")
                return
        new_book = Book(isbn, title, author, copies)
        self.books.append(new_book)
        self.update_dashboard_counts()
        self.update_books_tree()
        self.clear_book_form()
        self.update_dashboard_counts()
        self.update_dashboard_chart()

        messagebox.showinfo("Success", "Book added successfully")
        # play_sound_async(r"C:\Users\HP\cours\.vscode\hh\act\POO\audio\new-recording-4-171501.mp3")
    
    def update_book(self):
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a book to update")
            return
            
        isbn = self.books_tree.item(selection)['values'][0]
        
        title = self.title_entry.get()
        author = self.author_entry.get()
        copies = self.copies_entry.get()
        
        if not all([title, author, copies]):
            messagebox.showerror("Error", "All fields must be filled")
            return
            
        try:
            copies = int(copies)
            if copies <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Copies must be a positive integer")
            return
            
        for book in self.books:
            if book.isbn == isbn:
                book.title = title
                book.author = author
                
                # Calculate difference in copies
                diff = copies - book.copies
                book.copies = copies
                book.available += diff
                
                if book.available < 0:
                    book.available = 0
                
                self.update_books_tree()
                self.clear_book_form()
                messagebox.showinfo("Success", "Book updated successfully")
                return
                
        messagebox.showerror("Error", "Book not found")
    
    def delete_book(self):
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a book to delete")
            return
            
        isbn = self.books_tree.item(selection)['values'][0]
        
        # Check if book is on loan
        for loan in self.loans:
            if loan.book_isbn == isbn and loan.return_date is None:
                messagebox.showerror("Error", "This book is currently on loan and cannot be deleted")
                return
                
        for i, book in enumerate(self.books):
            if book.isbn == isbn:
                self.books.pop(i)
                self.update_dashboard_counts()
                self.update_books_tree()
                self.clear_book_form()
                messagebox.showinfo("Success", "Book deleted successfully")
                return

        messagebox.showerror("Error", "Book not found")
    
    def clear_book_form(self):
        self.title_entry.delete(0, tk.END)
        self.isbn_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.copies_entry.delete(0, tk.END)
        self.books_tree.selection_remove(self.books_tree.selection())
    
    def on_book_select(self, event):
        selection = self.books_tree.selection()
        if selection:
            item = self.books_tree.item(selection)
            # self.clear_book_form()
            self.title_entry.delete(0, tk.END)
            self.isbn_entry.delete(0, tk.END)
            self.author_entry.delete(0, tk.END)
            self.copies_entry.delete(0, tk.END)
        
            self.title_entry.insert(0, item['values'][1])
            self.isbn_entry.insert(0, item['values'][0])
            self.author_entry.insert(0, item['values'][2])
            self.copies_entry.insert(0, item['values'][3])

    
    def update_books_tree(self):
        self.books_tree.delete(*self.books_tree.get_children())
        for book in self.books:
            self.books_tree.insert("", tk.END, values=(
                book.isbn,
                book.title,
                book.author,
                book.copies,
                book.available
            ))


    def update_member_combobox(self):
        self.member_display_list = [f"{member.name} ({member.id[:8]})" for member in self.members]
        self.member_id_map = {f"{member.name} ({member.id[:8]})": member.id for member in self.members}
    
        self.loan_member_combo['values'] = self.member_display_list
        self.loan_member_combo.set("🧑‍💼 Select a member...")


    # Member methods 
    def add_member(self):
        name = self.member_name_entry.get()
        email = self.member_email_entry.get()
        phone = self.member_phone_entry.get()
        
        
        if not all([name, email, phone]):
            messagebox.showerror("Error", "All fields must be filled")
            return
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            messagebox.showerror("Error", "Invalid email format")
            return
        phone_pattern = r'^\+212[0-9]{9}$'
        if not re.match(phone_pattern, phone):
            messagebox.showerror("Error", "Phone number must start with +212 and be followed by 9 digits")
            return
        new_member = Member(name, email, phone)
        self.members.append(new_member)
        self.update_dashboard_counts()
        self.update_members_tree()
        self.clear_member_form()
        self.update_member_combobox()
        self.update_dashboard_counts()
        self.update_dashboard_chart()

        messagebox.showinfo("Success", "Member added successfully")
    
    def update_member(self):
        selection = self.members_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a member to update")
            return
            
        member_id = self.members_tree.item(selection)['values'][0]
        
        name = self.member_name_entry.get()
        email = self.member_email_entry.get()
        phone = self.member_phone_entry.get()
        
        if not all([name, email, phone]):
            messagebox.showerror("Error", "All fields must be filled")
            return
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            messagebox.showerror("Error", "Invalid email format")
            return
        phone_pattern = r'^\+212[0-9]{9}$'
        if not re.match(phone_pattern, phone):
            messagebox.showerror("Error", "Phone number must start with +212 and be followed by 9 digits")
            return
        for member in self.members:
            if member.id == member_id:
                member.name = name
                member.email = email
                member.phone = phone
                
                self.update_members_tree()
                self.clear_member_form()
                messagebox.showinfo("Success", "Member updated successfully")
                return
                
        messagebox.showerror("Error", "Member not found")
    
    def delete_member(self):
        selection = self.members_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a member to delete")
            return

        member_id = str(self.members_tree.item(selection)['values'][0])  # Ensure it's string

    # Check if member has active loans
        for loan in self.loans:
            if str(loan.member_id) == member_id and loan.return_date is None:
                messagebox.showerror("Error", "This member has active loans and cannot be deleted")
                return

        for i, member in enumerate(self.members):
            if str(member.id) == member_id:
                self.members.pop(i)
                self.update_dashboard_counts()
                self.update_members_tree()
                self.clear_member_form()
                messagebox.showinfo("Success", "Member deleted successfully")
                return 

        messagebox.showerror("Error", "Member not found")

    
    def clear_member_form(self):
        self.member_name_entry.delete(0, tk.END)
        self.member_email_entry.delete(0, tk.END)
        self.member_phone_entry.delete(0, tk.END)
        self.members_tree.selection_remove(self.members_tree.selection())

    def on_member_select(self, event):
        selection = self.members_tree.selection()
        if selection:
            item = self.members_tree.item(selection)
            # self.clear_member_form()
            self.member_name_entry.delete(0, tk.END)
            self.member_email_entry.delete(0, tk.END)
            self.member_phone_entry.delete(0, tk.END)
            self.member_name_entry.insert(0, item['values'][1])
            self.member_email_entry.insert(0, item['values'][2])
            phone = str(item['values'][3])
            if not phone.startswith("+"):
                phone = "+" + phone
                self.member_phone_entry.insert(0, phone)
    
    def update_members_tree(self):
        self.members_tree.delete(*self.members_tree.get_children())
        for member in self.members:
            self.members_tree.insert("", tk.END, values=(
                member.id,
                member.name,
                member.email,
                member.phone
            ))
    

    # Loan methods 
    def loan_book(self):
        display_name = self.loan_member_combo.get()
        member_id = self.member_id_map.get(display_name)

        book_isbn = self.loan_isbn_entry.get()
        
        if not all([member_id, book_isbn]):
            messagebox.showerror("Error", "Please fill all fields")
            return
            
        if not member_id or not book_isbn:
            messagebox.showerror("Error", "Please select a member and enter the ISBN")
            return

        try:
            book_isbn = int(book_isbn)
        except ValueError:
            messagebox.showerror("Error", "ISBN must be a number")
            return
        # Check member exists
        member_exists = False
        for member in self.members:
            if member.id == member_id:
                member_exists = True
                break
                
        if not member_exists:
            messagebox.showerror("Error", "Member not found")
            return
            
        # Check book exists and is available
        book_found = None
        for book in self.books:
            if book.isbn == book_isbn:
                book_found = book
                break
                
        if not book_found:
            messagebox.showerror("Error", "Book not found")
            return
            
        if book_found.available <= 0:
            messagebox.showerror("Error", "This book is not available")
            return
            
        # Check if member already has this book on loan
        for loan in self.loans:
            if loan.member_id == member_id and loan.book_isbn == book_isbn and loan.return_date is None:
                messagebox.showerror("Error", "This member already has this book on loan")
                return
                
        # Process loan
        book_found.available -= 1
        new_loan = Loan(book_isbn, member_id)
        self.loans.append(new_loan)
        self.loan_member_combo.set("Select a member...")
        self.loan_isbn_entry.delete(0, tk.END)
        
        self.update_books_tree()
        self.update_loans_tree()
        self.update_dashboard_counts()
        self.update_dashboard_chart()
        messagebox.showinfo("Success", "Book loaned successfully")
    
    def return_book(self):
        display_name = self.loan_member_combo.get()
        member_id = self.member_id_map.get(display_name)
        book_isbn = self.loan_isbn_entry.get()
        
        if not all([member_id, book_isbn]):
            messagebox.showerror("Error", "Please fill all fields")
            return
        
        if not member_id:
            messagebox.showerror("Error", "Please select a valid member")
            return

        try:
            book_isbn = int(book_isbn)
        except ValueError:
            messagebox.showerror("Error", "ISBN must be a number")
            return

        # Find the loan
        loan_found = None
        for loan in self.loans:
            if (loan.member_id == member_id and 
                loan.book_isbn == book_isbn and 
                loan.return_date is None):
                loan_found = loan
                break
                
        if not loan_found:
            messagebox.showerror("Error", "Loan not found or already returned")
            return
            
        # Find the book
        book_found = None
        for book in self.books:
            if book.isbn == book_isbn:
                book_found = book
                break
                
        if not book_found:
            messagebox.showerror("Error", "Book not found")
            return
            
        # Process return
        loan_found.return_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        book_found.available += 1
        self.update_dashboard_counts()
        self.loan_member_combo.set("Select a member...")
        self.loan_isbn_entry.delete(0, tk.END)
        
        self.update_books_tree()
        self.update_loans_tree()
        self.update_dashboard_counts()
        self.update_dashboard_chart()

        messagebox.showinfo("Success", "Book returned successfully")
    
    def update_loans_tree(self):
        self.loans_tree.delete(*self.loans_tree.get_children())
        for i, loan in enumerate(self.loans):
            self.loans_tree.insert("", tk.END, values=(
                i+1,
                loan.book_isbn,
                loan.member_id,
                loan.loan_date,
                loan.return_date if loan.return_date else "On loan"
            ))