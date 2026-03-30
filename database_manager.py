import mysql.connector
from mysql.connector import Error
from typing import Optional, List, Dict
from dataclasses import dataclass
import json

@dataclass
class Student:
    """Student record class matching your existing structure"""
    student_id: str
    name: str
    program: str
    year: int
    
    def __str__(self):
        return f"{self.student_id} | {self.name} | {self.program} | Year {self.year}"

class DatabaseManager:
    """Handles all database operations with MySQL"""
    
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.connect()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',  # XAMPP default
                database='student_management_system',
                port=3306,
                autocommit=False
            )
            
            if self.connection.is_connected():
                self.cursor = self.connection.cursor(dictionary=True)
                print("✓ Connected to MySQL database")
                return True
                
        except Error as e:
            print(f"✗ Database connection error: {e}")
            return False
    
    def load_all_students(self) -> List[Student]:
        """Load all students from database into memory"""
        try:
            query = "SELECT * FROM students ORDER BY student_id"
            self.cursor.execute(query)
            results = self.cursor.fetchall()
            
            students = []
            for row in results:
                student = Student(
                    student_id=row['student_id'],
                    name=row['name'],
                    program=row['program'],
                    year=row['year']
                )
                students.append(student)
            return students
            
        except Error as e:
            print(f"Error loading students: {e}")
            return []
    
    def add_student(self, student: Student) -> bool:
        """Add a new student to database"""
        try:
            query = """
                INSERT INTO students (student_id, name, program, year)
                VALUES (%s, %s, %s, %s)
            """
            values = (student.student_id, student.name, student.program, student.year)
            self.cursor.execute(query, values)
            self.connection.commit()
            
            # Log the action
            self._log_action('INSERT', student.student_id, f"Added student: {student.name}")
            return True
            
        except Error as e:
            print(f"Error adding student: {e}")
            self.connection.rollback()
            return False
    
    def get_student_by_id(self, student_id: str) -> Optional[Student]:
        """Get a single student by ID"""
        try:
            query = "SELECT * FROM students WHERE student_id = %s"
            self.cursor.execute(query, (student_id,))
            result = self.cursor.fetchone()
            
            if result:
                return Student(
                    student_id=result['student_id'],
                    name=result['name'],
                    program=result['program'],
                    year=result['year']
                )
            return None
            
        except Error as e:
            print(f"Error fetching student: {e}")
            return None
    
    def update_student(self, student: Student) -> bool:
        """Update student information in database"""
        try:
            query = """
                UPDATE students 
                SET name = %s, program = %s, year = %s
                WHERE student_id = %s
            """
            values = (student.name, student.program, student.year, student.student_id)
            self.cursor.execute(query, values)
            self.connection.commit()
            
            # Log the action
            self._log_action('UPDATE', student.student_id, f"Updated student: {student.name}")
            return True
            
        except Error as e:
            print(f"Error updating student: {e}")
            self.connection.rollback()
            return False
    
    def delete_student(self, student_id: str) -> bool:
        """Delete a student from database"""
        try:
            # Get student info before deletion for logging
            student = self.get_student_by_id(student_id)
            
            query = "DELETE FROM students WHERE student_id = %s"
            self.cursor.execute(query, (student_id,))
            self.connection.commit()
            
            # Log the action
            if student:
                self._log_action('DELETE', student_id, f"Deleted student: {student.name}")
            return True
            
        except Error as e:
            print(f"Error deleting student: {e}")
            self.connection.rollback()
            return False
    
    def student_exists(self, student_id: str) -> bool:
        """Check if student exists in database"""
        try:
            query = "SELECT COUNT(*) as count FROM students WHERE student_id = %s"
            self.cursor.execute(query, (student_id,))
            result = self.cursor.fetchone()
            return result['count'] > 0
            
        except Error as e:
            print(f"Error checking student: {e}")
            return False
    
    def search_students(self, search_term: str) -> List[Student]:
        """Search students by name or ID"""
        try:
            query = """
                SELECT * FROM students 
                WHERE student_id LIKE %s OR name LIKE %s
                ORDER BY student_id
            """
            search_pattern = f"%{search_term}%"
            self.cursor.execute(query, (search_pattern, search_pattern))
            results = self.cursor.fetchall()
            
            students = []
            for row in results:
                student = Student(
                    student_id=row['student_id'],
                    name=row['name'],
                    program=row['program'],
                    year=row['year']
                )
                students.append(student)
            return students
            
        except Error as e:
            print(f"Error searching students: {e}")
            return []
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        try:
            stats = {}
            
            # Total students
            self.cursor.execute("SELECT COUNT(*) as total FROM students")
            stats['total_students'] = self.cursor.fetchone()['total']
            
            # Students per program
            self.cursor.execute("""
                SELECT program, COUNT(*) as count 
                FROM students 
                GROUP BY program
            """)
            stats['programs'] = self.cursor.fetchall()
            
            # Students per year
            self.cursor.execute("""
                SELECT year, COUNT(*) as count 
                FROM students 
                GROUP BY year
                ORDER BY year
            """)
            stats['years'] = self.cursor.fetchall()
            
            # Recent logs
            self.cursor.execute("""
                SELECT * FROM audit_log 
                ORDER BY timestamp DESC 
                LIMIT 10
            """)
            stats['recent_logs'] = self.cursor.fetchall()
            
            return stats
            
        except Error as e:
            print(f"Error getting statistics: {e}")
            return {}
    
    def _log_action(self, action: str, student_id: str, details: str):
        """Log actions to audit log"""
        try:
            query = """
                INSERT INTO audit_log (action_type, student_id, details)
                VALUES (%s, %s, %s)
            """
            self.cursor.execute(query, (action, student_id, details))
            self.connection.commit()
        except Error as e:
            print(f"Error logging action: {e}")
    
    def sync_from_db_to_memory(self):
        """Get all students from database (for loading into data structures)"""
        return self.load_all_students()
    
    def backup_database(self, filename: str = None):
        """Backup database to JSON file"""
        if not filename:
            from datetime import datetime
            filename = f"student_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            students = self.load_all_students()
            data = [s.__dict__ for s in students]
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            return True, filename
        except Exception as e:
            print(f"Backup error: {e}")
            return False, None
    
    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            print("Database connection closed")