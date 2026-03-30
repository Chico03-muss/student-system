import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from database_manager import DatabaseManager, Student

# Stack implementation for undo functionality
class Stack:
    """Stack implementation for undo operations"""
    def __init__(self):
        self.items = []
    
    def push(self, item):
        self.items.append(item)
    
    def pop(self):
        if not self.is_empty():
            return self.items.pop()
        return None
    
    def peek(self):
        if not self.is_empty():
            return self.items[-1]
        return None
    
    def is_empty(self):
        return len(self.items) == 0
    
    def size(self):
        return len(self.items)

class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Record Management System")
        self.root.geometry("900x650")
        
        # Initialize database manager
        self.db = DatabaseManager()
        
        # Initialize undo stack for deleted students
        self.undo_stack = Stack()
        
        # Check if database connected
        if not self.db.connection:
            messagebox.showerror(
                "Database Error",
                "Cannot connect to MySQL database!\n\n"
                "Please ensure:\n"
                "1. XAMPP MySQL is running\n"
                "2. Database 'student_management_system' exists\n\n"
                "The application will close."
            )
            root.destroy()
            return
        
        # Setup GUI
        self.setup_gui()
        
        # Load data from database
        self.load_from_database()
    
    def setup_gui(self):
        """Setup the main GUI layout"""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="STUDENT RECORD MANAGEMENT SYSTEM", 
                                font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Left panel - Input Form
        input_frame = ttk.LabelFrame(main_frame, text="Student Information", padding="10")
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # Form fields
        ttk.Label(input_frame, text="Student ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.id_entry = ttk.Entry(input_frame, width=20)
        self.id_entry.grid(row=0, column=1, pady=5)
        
        ttk.Label(input_frame, text="Name:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(input_frame, width=20)
        self.name_entry.grid(row=1, column=1, pady=5)
        
        ttk.Label(input_frame, text="Program:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.program_entry = ttk.Entry(input_frame, width=20)
        self.program_entry.grid(row=2, column=1, pady=5)
        
        ttk.Label(input_frame, text="Year:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.year_combo = ttk.Combobox(input_frame, values=[1, 2, 3, 4], width=18)
        self.year_combo.grid(row=3, column=1, pady=5)
        self.year_combo.set(1)
        
        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Row 1 buttons
        ttk.Button(button_frame, text="Add Student", command=self.add_student).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="Update Student", command=self.update_student).grid(row=0, column=1, padx=5)
        
        # Row 2 buttons
        ttk.Button(button_frame, text="Delete Student", command=self.delete_student).grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(button_frame, text="Search Student", command=self.search_student).grid(row=1, column=1, padx=5, pady=5)
        
        # Row 3 - Undo Delete button
        ttk.Button(button_frame, text="↩️ Undo Delete", command=self.undo_delete).grid(row=2, column=0, columnspan=2, pady=5)
        
        # Row 4 - Refresh button
        ttk.Button(button_frame, text="🔄 Refresh", command=self.display_all_students).grid(row=3, column=0, columnspan=2, pady=5)
        
        # Data Structure Justification
        justify_frame = ttk.LabelFrame(main_frame, text="Data Structures & Features", padding="10")
        justify_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=5, pady=10)
        
        justifications = [
            "• MySQL Database: Persistent storage with ACID compliance",
            "• Stack: Undo functionality - stores deleted records for recovery",
            "• Indexed Queries: Fast student lookup by ID",
            "• Audit Trail: All operations logged in database"
        ]
        
        for i, text in enumerate(justifications):
            ttk.Label(justify_frame, text=text).grid(row=i, column=0, sticky=tk.W)
        
        # Right panel - Student List
        list_frame = ttk.LabelFrame(main_frame, text="Student Records", padding="10")
        list_frame.grid(row=1, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # Treeview for displaying students
        columns = ('ID', 'Name', 'Program', 'Year')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        # Define headings
        self.tree.heading('ID', text='Student ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Program', text='Program')
        self.tree.heading('Year', text='Year')
        
        # Set column widths
        self.tree.column('ID', width=100)
        self.tree.column('Name', width=150)
        self.tree.column('Program', width=150)
        self.tree.column('Year', width=50)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack tree and scrollbar
        self.tree.grid(row=0, column=0)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Status bar
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Bind tree selection
        self.tree.bind('<<TreeviewSelect>>', self.on_student_select)
    
    def load_from_database(self):
        """Load students from database"""
        students = self.db.load_all_students()
        self.display_all_students()
        
        if len(students) > 0:
            self.update_status(f"Loaded {len(students)} students from database")
        else:
            self.load_sample_data()
    
    def load_sample_data(self):
        """Load sample data into empty database"""
        sample_students = [
            Student("S001", "John Doe", "Computer Science", 2),
            Student("S002", "Jane Smith", "Information Technology", 3),
            Student("S003", "Bob Johnson", "Data Science", 1),
            Student("S004", "Alice Brown", "Software Engineering", 4),
            Student("S005", "Charlie Wilson", "Computer Science", 2),
        ]
        
        for student in sample_students:
            self.db.add_student(student)
        
        self.display_all_students()
        self.update_status("Sample data loaded into database")
    
    def add_student(self):
        """Add a new student"""
        student_id = self.id_entry.get().strip()
        name = self.name_entry.get().strip()
        program = self.program_entry.get().strip()
        
        try:
            year = int(self.year_combo.get())
        except ValueError:
            messagebox.showerror("Error", "Please select a valid year")
            return
        
        if not all([student_id, name, program]):
            messagebox.showerror("Error", "All fields are required!")
            return
        
        # Check if student exists
        if self.db.student_exists(student_id):
            messagebox.showerror("Error", f"Student with ID {student_id} already exists!")
            return
        
        # Add to database
        new_student = Student(student_id, name, program, year)
        
        if self.db.add_student(new_student):
            self.clear_entries()
            self.display_all_students()
            self.update_status(f"Added student: {name}")
            messagebox.showinfo("Success", "Student added successfully!")
        else:
            messagebox.showerror("Error", "Failed to add student")
    
    def search_student(self):
        """Search student by ID"""
        student_id = simpledialog.askstring("Search Student", "Enter Student ID:")
        
        if student_id:
            student = self.db.get_student_by_id(student_id)
            
            if student:
                details = f"ID: {student.student_id}\nName: {student.name}\nProgram: {student.program}\nYear: {student.year}"
                messagebox.showinfo("Student Found", details)
                self.highlight_student(student_id)
                self.update_status(f"Found student: {student.name}")
            else:
                messagebox.showerror("Not Found", f"No student found with ID: {student_id}")
    
    def update_student(self):
        """Update selected student"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showerror("Error", "Please select a student to update")
            return
        
        item = self.tree.item(selected[0])
        student_id = item['values'][0]
        
        # Get current student
        student = self.db.get_student_by_id(student_id)
        
        if student:
            # Create update dialog
            update_window = tk.Toplevel(self.root)
            update_window.title("Update Student")
            update_window.geometry("300x250")
            update_window.transient(self.root)
            update_window.grab_set()
            
            ttk.Label(update_window, text="Update Student Information", font=('Arial', 12, 'bold')).pack(pady=10)
            
            # Name
            ttk.Label(update_window, text="Name:").pack()
            name_entry = ttk.Entry(update_window, width=30)
            name_entry.insert(0, student.name)
            name_entry.pack(pady=5)
            
            # Program
            ttk.Label(update_window, text="Program:").pack()
            program_entry = ttk.Entry(update_window, width=30)
            program_entry.insert(0, student.program)
            program_entry.pack(pady=5)
            
            # Year
            ttk.Label(update_window, text="Year:").pack()
            year_combo = ttk.Combobox(update_window, values=[1, 2, 3, 4], width=27)
            year_combo.set(student.year)
            year_combo.pack(pady=5)
            
            def save_update():
                updated_student = Student(
                    student_id=student_id,
                    name=name_entry.get().strip(),
                    program=program_entry.get().strip(),
                    year=int(year_combo.get())
                )
                
                if self.db.update_student(updated_student):
                    self.display_all_students()
                    update_window.destroy()
                    self.update_status(f"Updated student: {updated_student.name}")
                    messagebox.showinfo("Success", "Student updated successfully!")
                else:
                    messagebox.showerror("Error", "Failed to update student")
            
            ttk.Button(update_window, text="Save Changes", command=save_update).pack(pady=20)
    
    def delete_student(self):
        """Delete selected student and store in undo stack"""
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showerror("Error", "Please select a student to delete")
            return
        
        item = self.tree.item(selected[0])
        student_id = item['values'][0]
        student_name = item['values'][1]
        student_program = item['values'][2]
        student_year = item['values'][3]
        
        # Confirm deletion
        if messagebox.askyesno("Confirm Delete", f"Delete student {student_name}?"):
            # Get full student object before deletion for undo
            student = self.db.get_student_by_id(student_id)
            
            if student:
                # Delete from database
                if self.db.delete_student(student_id):
                    # Push to undo stack for potential recovery
                    self.undo_stack.push(student)
                    self.display_all_students()
                    self.update_status(f"Deleted student: {student_name} (can be undone)")
                    
                    # Show undo option message
                    messagebox.showinfo(
                        "Student Deleted", 
                        f"Student {student_name} has been deleted.\n\n"
                        f"You can use the 'Undo Delete' button to restore this student."
                    )
                else:
                    messagebox.showerror("Error", "Failed to delete student")
    
    def undo_delete(self):
        """Undo the last delete operation"""
        # Get the last deleted student from stack
        last_deleted = self.undo_stack.pop()
        
        if last_deleted:
            # Check if student already exists (in case of multiple undos)
            if self.db.student_exists(last_deleted.student_id):
                messagebox.showwarning(
                    "Cannot Undo", 
                    f"Student {last_deleted.name} already exists in the database!"
                )
                return
            
            # Restore the student to database
            if self.db.add_student(last_deleted):
                self.display_all_students()
                self.update_status(f"Undo successful! Restored: {last_deleted.name}")
                messagebox.showinfo(
                    "Undo Successful", 
                    f"Successfully restored student:\n"
                    f"ID: {last_deleted.student_id}\n"
                    f"Name: {last_deleted.name}\n"
                    f"Program: {last_deleted.program}\n"
                    f"Year: {last_deleted.year}"
                )
            else:
                messagebox.showerror("Error", "Failed to restore student")
                # Push back to stack if restore failed
                self.undo_stack.push(last_deleted)
        else:
            # No student to undo
            messagebox.showinfo(
                "Undo Unavailable", 
                "No deleted records to undo.\n\n"
                "The undo stack is empty. Delete a student first to enable undo."
            )
    
    def display_all_students(self):
        """Display all students in treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get all students from database
        students = self.db.load_all_students()
        
        # Add to treeview
        for student in students:
            self.tree.insert('', tk.END, values=(
                student.student_id, 
                student.name, 
                student.program, 
                student.year
            ))
        
        # Update status with count
        if students:
            self.update_status(f"Showing {len(students)} students")
    
    def on_student_select(self, event):
        """Handle student selection in treeview"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            
            # Fill form with selected student's data
            self.id_entry.delete(0, tk.END)
            self.id_entry.insert(0, values[0])
            self.name_entry.delete(0, tk.END)
            self.name_entry.insert(0, values[1])
            self.program_entry.delete(0, tk.END)
            self.program_entry.insert(0, values[2])
            self.year_combo.set(values[3])
    
    def highlight_student(self, student_id):
        """Highlight a specific student in the treeview"""
        for item in self.tree.get_children():
            if self.tree.item(item)['values'][0] == student_id:
                self.tree.selection_set(item)
                self.tree.see(item)
                break
    
    def clear_entries(self):
        """Clear all input fields"""
        self.id_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.program_entry.delete(0, tk.END)
        self.year_combo.set(1)
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_bar.config(text=message)
        # Optional: clear status after 3 seconds
        self.root.after(3000, lambda: self.status_bar.config(text="Ready"))
    
    def __del__(self):
        """Close database connection on exit"""
        if hasattr(self, 'db'):
            self.db.close()

# ========== MAIN PROGRAM ==========

def main():
    root = tk.Tk()
    app = StudentManagementSystem(root)
    
    # Handle window close
    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            if hasattr(app, 'db'):
                app.db.close()
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()