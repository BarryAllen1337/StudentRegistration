import tkinter as tk
from tkinter import messagebox, ttk
from services import StudentService
from auth_service import AuthService
from auth_window import AuthWindow

class StudentApp:
    def __init__(self, root, auth_service: AuthService):
        self.root = root
        self.auth_service = auth_service
        self.root.title("Система учета оценок студентов")
        self.root.geometry("900x700")
        
        if not self.auth_service.is_logged_in():
            messagebox.showerror("Ошибка", "Доступ запрещен. Пожалуйста, войдите.")
            self.root.destroy()
            return

        self.service = StudentService()
        self.students = []
        self.create_menu()

        self.create_widgets()
        self.load_students()

    def create_menu(self):
        """Создает меню с кнопкой 'Выйти'."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Выйти", command=self.logout)
        menubar.add_cascade(label="Файл", menu=file_menu)

    def logout(self):
        """Обработка выхода из системы."""
        self.auth_service.logout()
        self.root.destroy()
        auth_root = tk.Tk()
        AuthServiceInstance = AuthService()
        AuthWindow(auth_root, AuthServiceInstance, lambda: StudentApp(tk.Tk(), AuthServiceInstance))
        auth_root.mainloop()


    def load_students(self):
        """Загрузка списка студентов"""
        self.students = self.service.get_all_students()
        self.update_students_list()
    
    def create_widgets(self):

        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        left_frame = ttk.LabelFrame(main_frame, text="Управление", padding="10")
        left_frame.grid(row=0, column=0, sticky=(tk.N, tk.S), padx=5, pady=5)

        ttk.Button(left_frame, text="Добавить студента", 
                  command=self.add_student_dialog, width=20).pack(pady=5)
        ttk.Button(left_frame, text="Добавить оценку", 
                  command=self.add_grade_dialog, width=20).pack(pady=5)
        ttk.Button(left_frame, text="Показать оценки", 
                  command=self.show_grades_dialog, width=20).pack(pady=5)
        ttk.Button(left_frame, text="Удалить студента", 
                  command=self.delete_student_dialog, width=20).pack(pady=5)
        ttk.Button(left_frame, text="Обновить список", 
                  command=self.load_students, width=20).pack(pady=5)

        right_frame = ttk.LabelFrame(main_frame, text="Список студентов", padding="10")
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)

        columns = ("ID", "Имя")
        self.tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Имя", text="Имя")
        self.tree.column("ID", width=100)
        self.tree.column("Имя", width=200)
        
        scrollbar = ttk.Scrollbar(right_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.grades_frame = ttk.LabelFrame(main_frame, text="Оценки студента", padding="10")
        self.grades_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        self.grades_text = tk.Text(self.grades_frame, height=12, width=80, font=("Courier", 10))
        scrollbar_text = ttk.Scrollbar(self.grades_frame, orient="vertical", command=self.grades_text.yview)
        self.grades_text.configure(yscrollcommand=scrollbar_text.set)
        
        self.grades_text.pack(side="left", fill="both", expand=True)
        scrollbar_text.pack(side="right", fill="y")
    
    def update_students_list(self):
        """Обновление списка студентов в таблице"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for student in self.students:
            self.tree.insert("", "end", values=(student["id"], student["name"]))
    
    def add_student_dialog(self):
        """Диалог добавления студента"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить студента")
        dialog.geometry("300x120")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Имя студента:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        name_entry = ttk.Entry(dialog, width=25)
        name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        def add():
            name = name_entry.get().strip()
            
            if not name:
                messagebox.showerror("Ошибка", "Введите имя студента")
                return
            
            success = self.service.add_student(name)
            if success:
                self.load_students()
                dialog.destroy()
                messagebox.showinfo("Успех", "Студент добавлен")
            else:
                messagebox.showerror("Ошибка", "Ошибка при добавлении студента")
        
        ttk.Button(dialog, text="Добавить", command=add).grid(row=1, column=0, columnspan=2, pady=10)
        ttk.Button(dialog, text="Отмена", command=dialog.destroy).grid(row=2, column=0, columnspan=2, pady=5)
    
    def add_grade_dialog(self):
        """Диалог добавления оценки"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить оценку")
        dialog.geometry("400x250")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="Студент:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        student_var = tk.StringVar()
        student_combo = ttk.Combobox(dialog, textvariable=student_var, width=25, state="readonly")
        student_combo.grid(row=0, column=1, padx=5, pady=5)

        students = self.service.get_all_students()
        student_combo['values'] = [f"{student['id']} - {student['name']}" for student in students]
        
        ttk.Label(dialog, text="Предмет:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        subject_entry = ttk.Entry(dialog, width=25)
        subject_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(dialog, text="Оценка (1-5):").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        grade_var = tk.StringVar()
        grade_combo = ttk.Combobox(dialog, textvariable=grade_var, width=25, state="readonly")
        grade_combo['values'] = ['1', '2', '3', '4', '5']
        grade_combo.grid(row=2, column=1, padx=5, pady=5)
        
        def add():
            try:
                student_selection = student_var.get()
                subject = subject_entry.get().strip()
                grade = int(grade_var.get())
                
                if not student_selection:
                    messagebox.showerror("Ошибка", "Выберите студента")
                    return
                
                if not subject:
                    messagebox.showerror("Ошибка", "Введите предмет")
                    return

                student_id = student_selection.split(' - ')[0]
                
                success = self.service.add_grade(student_id, subject, grade)
                if success:
                    dialog.destroy()
                    messagebox.showinfo("Успех", "Оценка добавлена")
                else:
                    messagebox.showerror("Ошибка", "Ошибка при добавлении оценки")
            except ValueError:
                messagebox.showerror("Ошибка", "Выберите оценку от 1 до 5")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Произошла ошибка: {e}")
        
        ttk.Button(dialog, text="Добавить", command=add).grid(row=3, column=0, columnspan=2, pady=10)
        ttk.Button(dialog, text="Отмена", command=dialog.destroy).grid(row=4, column=0, columnspan=2, pady=5)
    
    def show_grades_dialog(self):
        """Диалог показа оценок"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Показать оценки")
        dialog.geometry("400x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Студент:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        student_var = tk.StringVar()
        student_combo = ttk.Combobox(dialog, textvariable=student_var, width=25, state="readonly")
        student_combo.grid(row=0, column=1, padx=5, pady=5)

        students = self.service.get_all_students()
        student_combo['values'] = [f"{student['id']} - {student['name']}" for student in students]
        
        def show():
            student_selection = student_var.get()
            if not student_selection:
                messagebox.showerror("Ошибка", "Выберите студента")
                return

            student_id = student_selection.split(' - ')[0]
            
            student_data = self.service.get_student_grades(student_id)
            if student_data:
                self.display_grades(student_data)
                dialog.destroy()
            else:
                messagebox.showerror("Ошибка", "Студент не найден")
        
        ttk.Button(dialog, text="Показать", command=show).grid(row=1, column=0, columnspan=2, pady=10)
        ttk.Button(dialog, text="Отмена", command=dialog.destroy).grid(row=2, column=0, columnspan=2, pady=5)
    
    def display_grades(self, student_data):
        """Отображение оценок студента"""
        self.grades_text.delete(1.0, tk.END)
        
        text = f"=== Оценки студента: {student_data['name']} (ID: {student_data['id']}) ===\n\n"
        
        if student_data.get('subjects'):
            for subject, grades in student_data['subjects'].items():
                avg = student_data['averages'][subject]
                text += f"{subject}: Оценки {grades}, Средний: {avg}\n"
        else:
            text += "Нет оценок\n"
        
        self.grades_text.insert(1.0, text)
    
    def delete_student_dialog(self):
        """Диалог удаления студента"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Ошибка", "Выберите студента для удаления")
            return
        
        item = self.tree.item(selected[0])
        student_id, student_name = item['values'][0], item['values'][1]
        
        if messagebox.askyesno("Подтверждение", f"Удалить студента {student_name}?"):
            success = self.service.delete_student(student_id)
            if success:
                self.load_students()
                self.grades_text.delete(1.0, tk.END)
                messagebox.showinfo("Успех", "Студент удален")
            else:
                messagebox.showerror("Ошибка", "Не удалось удалить студента")

def main():
    auth_service = AuthService()
    root = tk.Tk()
    AuthWindow(root, auth_service, lambda: StudentApp(tk.Tk(), auth_service))
    root.mainloop()

if __name__ == "__main__":
    main()