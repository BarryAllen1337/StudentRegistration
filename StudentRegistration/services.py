from database import db
from typing import List, Dict, Any

class StudentService:
    def get_all_students(self) -> List[Dict[str, Any]]:
        query = "SELECT id, name FROM students ORDER BY name"
        result = db.execute_query(query)
        return result if result else []
    
    def get_student_grades(self, student_id: str) -> Dict[str, Any]:

        student_query = "SELECT id, name FROM students WHERE id = %s"
        student_result = db.execute_query(student_query, (student_id,))
        
        if not student_result:
            return None
        
        student_data = student_result[0]

        grades_query = "SELECT subject, grade FROM grades WHERE student_id = %s ORDER BY subject"
        grades_result = db.execute_query(grades_query, (student_id,))

        subjects = {}
        if grades_result:
            for row in grades_result:
                subject = row['subject']
                grade = row['grade']
                if subject not in subjects:
                    subjects[subject] = []
                subjects[subject].append(grade)
        

        averages = {}
        for subject, grades in subjects.items():
            averages[subject] = round(sum(grades) / len(grades), 2)
        
        return {
            "id": student_data['id'],
            "name": student_data['name'],
            "subjects": subjects,
            "averages": averages,
            "total_grades": sum(len(grades) for grades in subjects.values())
        }
    
    def add_student(self, name: str) -> bool:

        from datetime import datetime
        student_id = f"S{datetime.now().strftime('%Y%m%d%H%M%S')}"

        insert_query = "INSERT INTO students (id, name) VALUES (%s, %s)"
        return db.execute_query(insert_query, (student_id, name))
    
    def add_grade(self, student_id: str, subject: str, grade: int) -> bool:
        if not 1 <= grade <= 5:
            return False

        check_query = "SELECT id FROM students WHERE id = %s"
        check_result = db.execute_query(check_query, (student_id,))
        
        if not check_result:
            return False

        insert_query = """
            INSERT INTO grades (student_id, subject, grade) 
            VALUES (%s, %s, %s)
        """
        success = db.execute_query(insert_query, (student_id, subject, grade))
        return success is not False
    
    def delete_student(self, student_id: str) -> bool:

        check_query = "SELECT id FROM students WHERE id = %s"
        check_result = db.execute_query(check_query, (student_id,))
        
        if not check_result:
            return False

        delete_grades_query = "DELETE FROM grades WHERE student_id = %s"
        db.execute_query(delete_grades_query, (student_id,))

        delete_query = "DELETE FROM students WHERE id = %s"
        return db.execute_query(delete_query, (student_id,))
    
    def get_student_by_id(self, student_id: str) -> Dict[str, Any]:
        query = "SELECT id, name FROM students WHERE id = %s"
        result = db.execute_query(query, (student_id,))
        return result[0] if result else None