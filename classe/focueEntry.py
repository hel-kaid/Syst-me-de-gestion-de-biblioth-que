import tkinter as tk

#forme dyal les foemulaires
class FocusEntry(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=master["bg"])
        self.entry = tk.Entry(self, bd=0, width="50",relief="flat", **kwargs)
        self.underline = tk.Frame(self, height=2, bg="gray", bd=0)

        self.entry.pack(fill='x')
        self.underline.pack(fill='x')

        self.entry.bind("<FocusIn>", self.on_focus_in)
        self.entry.bind("<FocusOut>", self.on_focus_out)

    def on_focus_in(self, event):
        self.underline.config(bg="blue")  

    def on_focus_out(self, event):
        self.underline.config(bg="gray")  

    def get(self):
        return self.entry.get()

    def insert(self, index, text):
        self.entry.insert(index, text)

    def delete(self, start, end):
        self.entry.delete(start, end)

    def bind(self, sequence, func):
        self.entry.bind(sequence, func)