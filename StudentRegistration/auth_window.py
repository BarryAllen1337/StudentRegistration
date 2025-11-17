import tkinter as tk
from tkinter import messagebox, ttk
from auth_service import AuthService

class AuthWindow:
    def __init__(self, root, auth_service: AuthService, on_success_callback):
        self.root = root
        self.auth_service = auth_service
        self.on_success_callback = on_success_callback
        self.root.title("Вход / Регистрация")
        self.root.geometry("350x250")
        self.root.resizable(False, False)

        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding="20")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(frame, text="Имя пользователя:").grid(row=0, column=0, sticky="w", pady=2)
        self.username_entry = ttk.Entry(frame, width=25)
        self.username_entry.grid(row=1, column=0, columnspan=2, sticky="ew", pady=2)

        ttk.Label(frame, text="Пароль:").grid(row=2, column=0, sticky="w", pady=2)
        self.password_entry = ttk.Entry(frame, width=25, show="*")
        self.password_entry.grid(row=3, column=0, columnspan=2, sticky="ew", pady=2)

        self.login_button = ttk.Button(frame, text="Войти", command=self.login)
        self.login_button.grid(row=4, column=0, pady=10, padx=(0, 5))

        self.register_button = ttk.Button(frame, text="Регистрация", command=self.register)
        self.register_button.grid(row=4, column=1, pady=10, padx=(5, 0))

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Ошибка", "Введите имя пользователя и пароль.")
            return

        if self.auth_service.login_user(username, password):
            messagebox.showinfo("Успех", f"Добро пожаловать, {username}!")
            self.root.destroy()
            self.on_success_callback()
        else:
            messagebox.showerror("Ошибка", "Неверное имя пользователя или пароль.")

    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Ошибка", "Введите имя пользователя и пароль.")
            return

        if len(password) < 6:
            messagebox.showerror("Ошибка", "Пароль должен быть не менее 6 символов.")
            return

        if self.auth_service.register_user(username, password):
            messagebox.showinfo("Успех", f"Пользователь {username} успешно зарегистрирован. Теперь войдите.")
        else:
            messagebox.showerror("Ошибка", f"Пользователь {username} уже существует.")
