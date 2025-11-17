import psycopg2
from psycopg2.extras import RealDictCursor
from settings import settings
import hashlib
import secrets

class Database:
    def __init__(self):
        self.connection = None
        self.connect()
        self.init_db()
    
    def connect(self):
        try:
            self.connection = psycopg2.connect(
                host=settings.DB_HOST,
                port=settings.DB_PORT,
                user=settings.DB_USER,
                password=settings.DB_PASS,
                database=settings.DB_NAME
            )
            print("Успешное подключение к базе данных")
        except Exception as e:
            print(f"Ошибка подключения к базе данных: {e}")

    def init_db(self):
        """Инициализирует таблицы при запуске, если их нет."""
        with self.get_cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(128) NOT NULL,
                    salt VARCHAR(64) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id VARCHAR(20) PRIMARY KEY,
                    name VARCHAR(255) NOT NULL
                );
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS grades (
                    id SERIAL PRIMARY KEY,
                    student_id VARCHAR(20),
                    subject VARCHAR(100) NOT NULL,
                    grade INTEGER CHECK (grade >= 1 AND grade <= 5),
                    FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE
                );
            """)
        self.connection.commit()
        print("Таблицы инициализированы.")
    
    def get_cursor(self):
        if self.connection and not self.connection.closed:
            return self.connection.cursor(cursor_factory=RealDictCursor)
        else:
            self.connect()
            return self.connection.cursor(cursor_factory=RealDictCursor)
    
    def execute_query(self, query, params=None):
        try:
            print(f"Выполняем запрос: {query}")
            print(f"Параметры: {params}")
            
            with self.get_cursor() as cursor:
                cursor.execute(query, params or ())
                if query.strip().upper().startswith('SELECT'):
                    result = cursor.fetchall()
                    print(f"Результат: {result}")
                    return result
                self.connection.commit()
                print("Запрос выполнен успешно")
                return True
        except Exception as e:
            print(f"Ошибка выполнения запроса: {e}")
            if self.connection:
                self.connection.rollback()
            return False
    
    def close(self):
        if self.connection and not self.connection.closed:
            self.connection.close()

    def create_user(self, username: str, password_hash: str, salt: str):
        query = "INSERT INTO users (username, password_hash, salt) VALUES (%s, %s, %s)"
        return self.execute_query(query, (username, password_hash, salt))

    def get_user(self, username: str):
        query = "SELECT id, username, password_hash, salt FROM users WHERE username = %s"
        result = self.execute_query(query, (username,))
        return result[0] if result else None

db = Database()