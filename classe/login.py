import tkinter as tk
import cv2
from PIL import Image, ImageTk
from tkinter import messagebox








class Login:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.video_running = True
        self.login_frame = tk.Frame(root)
        self.login_frame.pack(fill="both", expand=True)
        self.cap = cv2.VideoCapture(r"C:\Users\HP\cours\.vscode\hh\act\POO\videos\Untitled video - Made with Clipchamp (2).mp4")
        self.canvas = tk.Canvas(self.login_frame, width=1100, height=600)
        self.canvas.place(relwidth=1, relheight=1)
        self.update_video()
        self.create_login_form()




    def update_video(self):
        if not self.video_running:
            return

        ret, frame = self.cap.read()
        if ret:
            frame = cv2.resize(frame, (1920, 1080))
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.frame_image = ImageTk.PhotoImage(Image.fromarray(frame_rgb))
            if self.canvas.winfo_exists():
                self.canvas.create_image(0, 0, image=self.frame_image, anchor="nw")
            self.root.after(20, self.update_video)
        else:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.root.after(20, self.update_video)


    def create_login_form(self):
        self.title_lbl = tk.Label(self.login_frame, text="Admin Login", font=('Times New Roman', 30, 'bold'), bg="#2e11fc", fg='white')
        self.canvas.create_window(770, 200, window=self.title_lbl)

        self.username_lbl = tk.Label(self.login_frame, text="Username:", font=("Times New Roman", 18, "bold"), bg="#2e11fc", fg="white")
        self.canvas.create_window(650, 300, window=self.username_lbl)
        self.entry_username = tk.Entry(self.login_frame, font=("Arial", 12), width=20)
        self.canvas.create_window(830, 300, window=self.entry_username)

        self.password_lbl = tk.Label(self.login_frame, text="Password:", font=("Times New Roman", 18, "bold"), bg="#2e11fc", fg="white")
        self.canvas.create_window(650, 380, window=self.password_lbl)
        self.entry_password = tk.Entry(self.login_frame, font=("Arial", 12), width=20, show="*")
        self.canvas.create_window(830, 380, window=self.entry_password)

        login_btn = tk.Button(self.login_frame, text="Login", font=("Times New Roman", 15, "bold"), bg="#2e11fc", fg="white", width=20, command=self.check_login)
        self.canvas.create_window(770, 500, window=login_btn)

    def check_login(self):
        username = self.entry_username.get()
        password = self.entry_password.get()
        if username == "admin" and password == "admin":
            messagebox.showinfo("Login Successful", "Welcome to the system!")
            self.video_running = False
            self.login_frame.destroy()
            self.on_login_success()
        else:
            messagebox.showerror("Error", "Incorrect username or password")