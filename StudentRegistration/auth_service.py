from database import db
import hashlib
import secrets

class AuthService:
    def __init__(self):
        self.current_user = None

    def _generate_salt(self):
        return secrets.token_hex(32)

    def _hash_password(self, password: str, salt: str) -> str:
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        return pwd_hash.hex()

    def register_user(self, username: str, password: str) -> bool:
        existing_user = db.get_user(username)
        if existing_user:
            print(f"Пользователь {username} уже существует.")
            return False

        salt = self._generate_salt()
        password_hash = self._hash_password(password, salt)
        success = db.create_user(username, password_hash, salt)
        if success:
            print(f"Пользователь {username} зарегистрирован.")
        return success

    def login_user(self, username: str, password: str) -> bool:
        user_data = db.get_user(username)
        if not user_data:
            print("Пользователь не найден.")
            return False

        stored_hash = user_data['password_hash']
        salt = user_data['salt']
        input_hash = self._hash_password(password, salt)

        if stored_hash == input_hash:
            self.current_user = {'id': user_data['id'], 'username': user_data['username']}
            print(f"Вход выполнен пользователем {username}.")
            return True
        else:
            print("Неверный пароль.")
            return False

    def logout(self):
        self.current_user = None
        print("Выход выполнен.")

    def is_logged_in(self) -> bool:
        return self.current_user is not None

    def get_current_user(self):
        return self.current_user