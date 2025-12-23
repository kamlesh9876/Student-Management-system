import mysql.connector
from mysql.connector import Error
from config import Config
import hashlib
from datetime import datetime

class DatabaseManager:
    
    def __init__(self):
        self.config = Config.MYSQL_CONFIG
        self.connection = None
    
    def connect(self):
        try:
            self.connection = mysql.connector.connect(**self.config)
            if self.connection.is_connected():
                print("Connected to MySQL database")
                return True
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return False
        return False
    
    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL connection closed")
    
    def execute_query(self, query, params=None, fetch_one=False, fetch_all=False):
        cursor = None
        try:
            if not self.connection or not self.connection.is_connected():
                if not self.connect():
                    return None
            
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params)
            
            if fetch_one:
                result = cursor.fetchone()
            elif fetch_all:
                result = cursor.fetchall()
            else:
                self.connection.commit()
                result = cursor.rowcount
            
            return result
        except Error as e:
            print(f"Error executing query: {e}")
            if self.connection:
                self.connection.rollback()
            return None
        finally:
            if cursor:
                cursor.close()
    
    def get_student_by_id(self, student_id):
        query = "SELECT * FROM students WHERE student_id = %s AND is_active = TRUE"
        return self.execute_query(query, (student_id,), fetch_one=True)
    
    def get_student_by_email(self, email):
        query = "SELECT * FROM students WHERE email = %s AND is_active = TRUE"
        return self.execute_query(query, (email,), fetch_one=True)
    
    def verify_student_credentials(self, student_id, password):
        query = """
        SELECT student_id, name, email 
        FROM students 
        WHERE student_id = %s AND password = %s AND is_active = TRUE
        """
        return self.execute_query(query, (student_id, password), fetch_one=True)
    
    def create_student(self, student_id, password, name, email):
        query = """
        INSERT INTO students (student_id, password, name, email) 
        VALUES (%s, %s, %s, %s)
        """
        return self.execute_query(query, (student_id, password, name, email))
    
    def update_student(self, student_id, name=None, email=None):
        updates = []
        params = []
        
        if name:
            updates.append("name = %s")
            params.append(name)
        if email:
            updates.append("email = %s")
            params.append(email)
        
        if not updates:
            return False
        
        params.append(student_id)
        query = f"UPDATE students SET {', '.join(updates)} WHERE student_id = %s"
        return self.execute_query(query, params)
    
    def update_password(self, student_id, new_password):
        query = "UPDATE students SET password = %s WHERE student_id = %s"
        return self.execute_query(query, (new_password, student_id))
    
    def log_login_attempt(self, student_id, ip_address, success):
        query = """
        INSERT INTO login_attempts (student_id, ip_address, success) 
        VALUES (%s, %s, %s)
        """
        return self.execute_query(query, (student_id, ip_address, success))
    
    def get_login_attempts(self, student_id, limit=10):
        query = """
        SELECT * FROM login_attempts 
        WHERE student_id = %s 
        ORDER BY attempt_time DESC 
        LIMIT %s
        """
        return self.execute_query(query, (student_id, limit), fetch_all=True)
    
    def initialize_default_students(self):
        default_students = [
            ('STU001', 'password123', 'John Doe', 'john.doe@school.edu'),
            ('STU002', 'student456', 'Jane Smith', 'jane.smith@school.edu'),
            ('STU003', 'demo789', 'Mike Johnson', 'mike.johnson@school.edu')
        ]
        
        for student_id, password, name, email in default_students:
            existing = self.get_student_by_id(student_id)
            if not existing:
                self.create_student(student_id, password, name, email)
                print(f"Created default student: {student_id}")
    
    def test_connection(self):
        try:
            if self.connect():
                result = self.execute_query("SELECT 1 as test", fetch_one=True)
                if result and result.get('test') == 1:
                    print("Database connection test successful")
                    return True
            return False
        except Exception as e:
            print(f"Database connection test failed: {e}")
            return False

db = DatabaseManager()
