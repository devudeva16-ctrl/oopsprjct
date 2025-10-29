import mysql.connector
import random
import string
import sys
from datetime import datetime

# =========================================================
# 1. DATABASE CONFIGURATION (ENCAPSULATION)
# =========================================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'Mybro@1989',
    'database': 'camp4hospitalmngmntproject'
}

# =========================================================
# ENHANCED COLOR CODING AND STYLING CONSTANTS
# =========================================================
class Colors:
    """ANSI color codes for terminal output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    ORANGE = '\033[38;5;214m'
    LIGHT_BLUE = '\033[38;5;117m'
    LIGHT_GREEN = '\033[38;5;120m'
    LIGHT_PURPLE = '\033[38;5;183m'
    GOLD = '\033[38;5;220m'
    BRIGHT_CYAN = '\033[38;5;51m'
    BRIGHT_GREEN = '\033[38;5;46m'
    BRIGHT_YELLOW = '\033[38;5;226m'
    BRIGHT_MAGENTA = '\033[38;5;201m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

# Enhanced Style templates for different sections
class Styles:
    # Main Headers
    MAIN_HEADER = f"{Colors.CYAN}{Colors.BOLD}"
    SYSTEM_HEADER = f"{Colors.BRIGHT_CYAN}{Colors.BOLD}"
    STARTUP_BANNER = f"{Colors.BRIGHT_MAGENTA}{Colors.BOLD}"
    WELCOME_BANNER = f"{Colors.BRIGHT_YELLOW}{Colors.BOLD}"
    
    # Section Headers
    LOGIN_HEADER = f"{Colors.MAGENTA}{Colors.BOLD}"
    STAFF_HEADER = f"{Colors.LIGHT_BLUE}{Colors.BOLD}"
    BILLING_HEADER = f"{Colors.LIGHT_GREEN}{Colors.BOLD}"
    ADMIN_HEADER = f"{Colors.ORANGE}{Colors.BOLD}"
    
    # Sub-section Headers
    SUB_HEADER = f"{Colors.LIGHT_PURPLE}{Colors.BOLD}"
    FORM_HEADER = f"{Colors.LIGHT_BLUE}{Colors.BOLD}"
    SEARCH_HEADER = f"{Colors.LIGHT_GREEN}{Colors.BOLD}"
    
    # Special Elements
    ID_HIGHLIGHT = f"{Colors.GOLD}{Colors.BOLD}"
    SUCCESS = f"{Colors.GREEN}{Colors.BOLD}"
    WARNING = f"{Colors.YELLOW}{Colors.BOLD}"
    ERROR = f"{Colors.RED}{Colors.BOLD}"
    INFO = f"{Colors.BLUE}{Colors.BOLD}"
    
    # Menu Types
    MAIN_MENU = f"{Colors.CYAN}{Colors.BOLD}"
    SUB_MENU = f"{Colors.LIGHT_BLUE}{Colors.BOLD}"
    ACTION_MENU = f"{Colors.LIGHT_GREEN}{Colors.BOLD}"
    
    # User Interface
    HIGHLIGHT = f"{Colors.WHITE}{Colors.BOLD}"
    INPUT_PROMPT = f"{Colors.WHITE}{Colors.BOLD}"
    RESET = Colors.END

# Icons and visual elements
ICONS = {
    "hospital": "🏥",
    "admin": "👨‍💼",
    "staff": "👥",
    "doctor": "👨‍⚕️",
    "patient": "👤",
    "search": "🔍",
    "add": "➕",
    "edit": "✏️",
    "delete": "🗑️",
    "money": "💰",
    "lock": "🔒",
    "key": "🔑",
    "success": "✅",
    "error": "❌",
    "warning": "⚠️",
    "info": "ℹ️",
    "back": "↩️",
    "exit": "🚪",
    "calendar": "📅",
    "location": "📍",
    "phone": "📞",
    "shift": "⏰",
    "qualification": "🎓",
    "department": "🏢",
    "database": "🗃️",
    "connection": "🌐",
    "id": "🆔",
    "billing": "💵",
    "update": "🔄",
    "view": "👁️",
    "list": "📋",
    "income": "📊",
    "transaction": "💳"
}

# =========================================================
# 2. DATABASE MANAGER CLASS (ABSTRACTION & ENCAPSULATION)
# =========================================================
class DatabaseManager:
    """Handles all low-level MySQL connection and disconnection logic."""

    def connect(self):
        """Attempts to establish a database connection."""
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            return conn
        except mysql.connector.Error as err:
            if err.errno == 1045: 
                raise ConnectionError(f"{Styles.ERROR}{ICONS['error']} Authentication failed. Please verify your username and password in DB_CONFIG.{Styles.RESET}")
            if err.errno == 1049: 
                raise ConnectionError(f"{Styles.ERROR}{ICONS['error']} Database not found. Please check the database name in DB_CONFIG.{Styles.RESET}")
            raise ConnectionError(f"{Styles.ERROR}{ICONS['error']} Failed to establish database connection: {err}{Styles.RESET}")
        except Exception as e:
            raise ConnectionError(f"{Styles.WARNING}{ICONS['warning']} An unexpected error occurred during connection: {e}{Styles.RESET}")

# =========================================================
# 3. ADMIN DAO CLASS (DATA ACCESS OBJECT)
# =========================================================
class AdminDAO:
    """Provides methods for Admin-related data access (login, lookups, inserts, updates, deletes)."""
    
    ALLOWED_STAFF_ROLES = ["Doctor", "Pharmacist", "Receptionist", "Lab Technician"]

    def __init__(self, db_manager):
        self.db_manager = db_manager

    # --- LOOKUP AND VALIDATION METHODS ---
    def get_role_id_by_name(self, role_name):
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor(dictionary=True) 
            query = "SELECT RoleId FROM Role WHERE RoleName = %s"
            cursor.execute(query, (role_name,))
            result = cursor.fetchone()
            return result['RoleId'] if result else None
        except Exception:
            return None
        finally:
            if conn: conn.close()
    
    def get_staff_id_by_credentials(self, username, password, role_id):
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = "SELECT StaffId FROM Staff WHERE UserName = %s AND Password = %s AND RoleId = %s"
            cursor.execute(query, (username, password, role_id))
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception:
            return None
        finally:
            if conn: conn.close()
        
    def get_lookup_options(self, table_name, id_col, name_col, role_filter=False):
        conn = None
        options = {}
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor(dictionary=True) 
            
            if role_filter and table_name == 'Role':
                placeholders = ', '.join(['%s'] * len(self.ALLOWED_STAFF_ROLES))
                query = f"SELECT {id_col}, {name_col} FROM {table_name} WHERE {name_col} IN ({placeholders})"
                cursor.execute(query, self.ALLOWED_STAFF_ROLES)
            else:
                query = f"SELECT {id_col}, {name_col} FROM {table_name}"
                cursor.execute(query)

            for row in cursor.fetchall():
                options[row[id_col]] = row[name_col]
            
            return options

        except Exception as err:
            return {}
        finally:
            if conn: conn.close()
    
    def get_departments_by_role(self, role_name):
        """Returns department options filtered by staff role."""
        role_department_mapping = {
            "Doctor": ["Doctor Details"],
            "Pharmacist": ["Pharmacy Details"], 
            "Lab Technician": ["Lab Technician Details"],
            "Receptionist": ["Receptionist Details"]
        }
        
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor(dictionary=True)
            
            if role_name in role_department_mapping:
                # Get only departments relevant to this role
                allowed_depts = role_department_mapping[role_name]
                placeholders = ', '.join(['%s'] * len(allowed_depts))
                query = f"SELECT DepartmentId, DepartmentName FROM Department WHERE DepartmentName IN ({placeholders})"
                cursor.execute(query, allowed_depts)
                
                options = {}
                for row in cursor.fetchall():
                    options[row['DepartmentId']] = row['DepartmentName']
                
                # If no departments found, create them automatically
                if not options:
                    self._create_missing_departments(conn, role_name, allowed_depts)
                    # Try query again after creating the departments
                    cursor.execute(query, allowed_depts)
                    options = {}
                    for row in cursor.fetchall():
                        options[row['DepartmentId']] = row['DepartmentName']
                
                return options
            else:
                # Fallback: show all departments
                query = "SELECT DepartmentId, DepartmentName FROM Department"
                cursor.execute(query)
                options = {}
                for row in cursor.fetchall():
                    options[row['DepartmentId']] = row['DepartmentName']
                return options
                
        except Exception as err:
            print(f"{Styles.ERROR}{ICONS['database']} Error fetching departments for role {role_name}: {err}{Styles.RESET}")
            return {}
        finally:
            if conn: conn.close()

    def _create_missing_departments(self, conn, role_name, department_names):
        """Creates missing departments for specific roles."""
        try:
            cursor = conn.cursor()
            
            # Find the next available DepartmentId
            cursor.execute("SELECT MAX(DepartmentId) as max_id FROM Department")
            result = cursor.fetchone()
            next_id = result[0] + 1 if result[0] else 506
            
            # Create mapping for department names to IDs
            role_department_ids = {
                "Doctor Details": next_id,
                "Pharmacy Details": next_id + 1,
                "Lab Technician Details": next_id + 2,
                "Receptionist Details": next_id + 3
            }
            
            # Insert missing departments
            for dept_name in department_names:
                if dept_name in role_department_ids:
                    insert_query = "INSERT INTO Department (DepartmentId, DepartmentName) VALUES (%s, %s)"
                    cursor.execute(insert_query, (role_department_ids[dept_name], dept_name))
            
            conn.commit()
            return True
            
        except Exception as err:
            print(f"{Styles.ERROR}{ICONS['error']} Failed to create departments for {role_name}: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
            
    def check_staff_id_exists(self, staff_id):
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = "SELECT COUNT(*) FROM Staff WHERE StaffId = %s"
            cursor.execute(query, (staff_id,))
            return cursor.fetchone()[0] > 0
        except Exception:
            return False
        finally:
            if conn: conn.close()

    def check_patient_id_exists(self, patient_id):
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = "SELECT COUNT(*) FROM Patient WHERE PatientId = %s"
            cursor.execute(query, (patient_id,))
            return cursor.fetchone()[0] > 0
        except Exception:
            return False
        finally:
            if conn: conn.close()

    def generate_next_staff_id(self, prefix="S", base_id=101):
        """Generates the next available StaffId based on the highest numeric ID for the given prefix."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = "SELECT StaffId FROM Staff"
            cursor.execute(query)
            results = cursor.fetchall()
            
            id_numbers = []
            for (staff_id,) in results:
                if staff_id and staff_id.startswith(prefix):
                    try:
                        num_part = staff_id.lstrip(prefix)
                        if num_part.isdigit():
                            id_numbers.append(int(num_part))
                    except ValueError:
                        pass

            next_id_num = max(id_numbers) + 1 if id_numbers else base_id
            return f"{prefix}{next_id_num}"

        except Exception as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error generating next Staff ID for prefix {prefix}: {err}{Styles.RESET}")
            return None
        finally:
            if conn: conn.close()

    # --- VIEW METHODS ---

    def get_staff_details(self, search_param=None, search_type='all'):
        """Fetches staff details based on search criteria."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor(dictionary=True) 
            
            base_query = """
                SELECT 
                    s.StaffId, s.FullName, r.RoleName, s.Qualification, 
                    s.Shift, s.DeskLocation, s.ContactNumber, s.AvailabilityStatus
                FROM Staff s
                JOIN Role r ON s.RoleId = r.RoleId
            """
            params = []
            
            if search_type == 'id':
                query = base_query + " WHERE s.StaffId = %s"
                params = [search_param]
            elif search_type == 'name':
                query = base_query + " WHERE s.FullName LIKE %s"
                params = [f"%{search_param}%"]
            elif search_type == 'role_id':
                query = base_query + " WHERE s.RoleId = %s"
                params = [search_param]
            else: # 'all'
                query = base_query
                
            cursor.execute(query, tuple(params))
            
            return cursor.fetchall()

        except Exception as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error fetching staff details: {err}{Styles.RESET}")
            return []
        finally:
            if conn: conn.close()

    # --- BILLING METHODS ---
    
    def get_all_billing_transactions(self):
        """Fetches all billing transactions from the database."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT 
                    TransactionId, PatientId, StaffId, 
                    TransactionDate, ServiceDescription, Amount
                FROM BillingTransaction 
                ORDER BY TransactionDate DESC
            """
            cursor.execute(query)
            return cursor.fetchall()
        except Exception as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error fetching billing transactions: {err}{Styles.RESET}")
            return []
        finally:
            if conn: conn.close()

    def get_hospital_income_summary(self):
        """Gets the total hospital income and transaction count."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor(dictionary=True)
            
            # Get total income
            query_total = "SELECT SUM(Amount) as TotalIncome, COUNT(*) as TotalTransactions FROM BillingTransaction"
            cursor.execute(query_total)
            total_result = cursor.fetchone()
            
            # Get today's income
            query_today = "SELECT SUM(Amount) as TodayIncome, COUNT(*) as TodayTransactions FROM BillingTransaction WHERE DATE(TransactionDate) = CURDATE()"
            cursor.execute(query_today)
            today_result = cursor.fetchone()
            
            # Get this month's income
            query_month = "SELECT SUM(Amount) as MonthIncome, COUNT(*) as MonthTransactions FROM BillingTransaction WHERE MONTH(TransactionDate) = MONTH(CURDATE()) AND YEAR(TransactionDate) = YEAR(CURDATE())"
            cursor.execute(query_month)
            month_result = cursor.fetchone()
            
            return {
                'total_income': total_result['TotalIncome'] or 0,
                'total_transactions': total_result['TotalTransactions'] or 0,
                'today_income': today_result['TodayIncome'] or 0,
                'today_transactions': today_result['TodayTransactions'] or 0,
                'month_income': month_result['MonthIncome'] or 0,
                'month_transactions': month_result['MonthTransactions'] or 0
            }
            
        except Exception as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error fetching income summary: {err}{Styles.RESET}")
            return {
                'total_income': 0,
                'total_transactions': 0,
                'today_income': 0,
                'today_transactions': 0,
                'month_income': 0,
                'month_transactions': 0
            }
        finally:
            if conn: conn.close()
            
    # --- INSERT METHODS ---
    
    def insert_new_staff(self, staff_data):
        """Inserts a new staff record into the Staff table, including ContactNumber."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            
            query = """
                INSERT INTO Staff 
                (StaffId, FullName, UserName, Password, RoleId, DepartmentId, Qualification, Shift, DeskLocation, ContactNumber, AvailabilityStatus) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'A')
            """
            values = (
                staff_data['StaffId'], staff_data['FullName'], staff_data['UserName'], 
                staff_data['Password'], staff_data['RoleId'], staff_data['DepartmentId'], 
                staff_data['Qualification'], staff_data['Shift'], staff_data['DeskLocation'],
                staff_data['ContactNumber']
            )
            
            cursor.execute(query, values)
            conn.commit()
            return True
        except mysql.connector.Error as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error inserting Staff: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
        except Exception as e:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Unexpected Error: {e}{Styles.RESET}")
            return False
        finally:
            if conn: conn.close()
            
    def insert_new_doctor_details(self, doctor_data):
        """Inserts doctor-specific details into the Doctor table."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = """
                INSERT INTO Doctor 
                (StaffId, SpecializationId, ConsultationFee, RoomLocation) 
                VALUES (%s, %s, %s, %s)
            """
            values = (
                doctor_data['StaffId'], 
                doctor_data['SpecializationId'], 
                doctor_data['ConsultationFee'], 
                doctor_data['RoomLocation']
            )
            cursor.execute(query, values)
            conn.commit()
            return True
        except mysql.connector.Error as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error inserting Doctor details: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
        except Exception:
            return False
        finally:
            if conn: conn.close()

    def log_billing_transaction(self, transaction_data):
        """Inserts a new billing transaction record into the BillingTransaction table."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = """
                INSERT INTO BillingTransaction 
                (TransactionId, PatientId, StaffId, TransactionDate, ServiceDescription, Amount) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            values = (
                transaction_data['TransactionId'], 
                transaction_data['PatientId'], 
                transaction_data['StaffId'], 
                transaction_data['TransactionDate'], 
                transaction_data['ServiceDescription'], 
                transaction_data['Amount']
            )
            cursor.execute(query, values)
            conn.commit()
            return True
        except mysql.connector.Error as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error logging transaction: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
        except Exception:
            return False
        finally:
            if conn: conn.close()

    # --- UPDATE METHODS ---
    
    def update_staff_details(self, staff_id, update_data):
        """Dynamically builds and executes the SQL UPDATE query for basic staff details."""
        if not update_data:
            return False 

        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            
            set_clauses = []
            values = []
            
            for column, value in update_data.items():
                set_clauses.append(f"{column} = %s")
                values.append(value)
            
            values.append(staff_id)
            
            set_clause_str = ", ".join(set_clauses)
            query = f"UPDATE Staff SET {set_clause_str} WHERE StaffId = %s"
            
            cursor.execute(query, tuple(values))
            conn.commit()
            
            return cursor.rowcount > 0
            
        except mysql.connector.Error as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error updating staff details: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
        except Exception as e:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Unexpected Error updating staff details: {e}{Styles.RESET}")
            return False
        finally:
            if conn: conn.close()

    def update_staff_availability(self, staff_id, availability_status):
        """Updates the AvailabilityStatus column for a given StaffId."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            query = "UPDATE Staff SET AvailabilityStatus = %s WHERE StaffId = %s"
            cursor.execute(query, (availability_status, staff_id))
            conn.commit()
            return cursor.rowcount > 0 
        except mysql.connector.Error as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error updating staff availability: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
        except Exception as e:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Unexpected Error updating availability: {e}{Styles.RESET}")
            return False
        finally:
            if conn: conn.close()
            
    # --- DELETE METHOD ---
    
    def delete_staff_record(self, staff_id):
        """
        Deletes a staff record from the Staff table and associated Doctor record.
        """
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            
            # 1. Delete associated Doctor record first to satisfy foreign key (it might exist)
            doctor_query = "DELETE FROM Doctor WHERE StaffId = %s"
            cursor.execute(doctor_query, (staff_id,))
            
            # 2. Delete the Staff record
            staff_query = "DELETE FROM Staff WHERE StaffId = %s"
            cursor.execute(staff_query, (staff_id,))
            
            conn.commit()
            
            return cursor.rowcount > 0 
            
        except mysql.connector.Error as err:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Error deleting staff record: {err}{Styles.RESET}")
            if conn: conn.rollback()
            return False
        except Exception as e:
            print(f"{Styles.ERROR}{ICONS['database']} DAO Unexpected Error deleting staff record: {e}{Styles.RESET}")
            return False
        finally:
            if conn: conn.close()


# =========================================================
# 4. ADMIN SERVICE CLASS (BUSINESS LOGIC) - ENHANCED UI
# =========================================================
class AdminService:
    """Service layer for Admin functionalities with enhanced UI."""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.dao = AdminDAO(self.db_manager) 
        
        self.is_running = True
        self.admin_role_id = None
        self.logged_in_staff_id = None
        self._check_initial_connection()
        
    def _check_initial_connection(self):
        """Tests database connection and sets running status."""
        try:
            conn = self.db_manager.connect()
            if conn: conn.close()
        except ConnectionError as e:
            print(f"{Styles.ERROR}{ICONS['connection']} Initial Connection Failed: {e}{Styles.RESET}")
            self.is_running = False
        except Exception:
            self.is_running = False

    def _print_system_startup(self):
        """Prints the system startup banner with enhanced colors."""
        print(f"\n{Styles.STARTUP_BANNER}{'='*350}{Styles.RESET}")
        print(f"{Styles.STARTUP_BANNER}           🏥 HOSPITAL MANAGEMENT SYSTEM STARTUP{Styles.RESET}")
        print(f"{Styles.STARTUP_BANNER}{'='*350}{Styles.RESET}")
        print(f"{Styles.WELCOME_BANNER}           🚀 Initializing System Components...{Styles.RESET}")
        print(f"{Styles.WELCOME_BANNER}           📊 Loading Database Connections...{Styles.RESET}")
        print(f"{Styles.WELCOME_BANNER}           🔒 Preparing Security Protocols...{Styles.RESET}")
        print(f"{Styles.STARTUP_BANNER}{'='*350}{Styles.RESET}")

    def _print_header(self, title, style=Styles.MAIN_HEADER, icon="hospital"):
        """Prints a formatted header with title and icon."""
        print(f"\n{style}{'='*60}{Styles.RESET}")
        print(f"{style}{ICONS[icon]} {title.upper()}{Styles.RESET}")
        print(f"{style}{'='*60}{Styles.RESET}")

    def _print_sub_header(self, title, icon="info"):
        """Prints a sub-header with different styling."""
        print(f"\n{Styles.SUB_HEADER}{ICONS[icon]} {title}{Styles.RESET}")
        print(f"{Styles.SUB_HEADER}{'-'*50}{Styles.RESET}")

    def _print_form_header(self, title, icon="info"):
        """Prints a form section header."""
        print(f"\n{Styles.FORM_HEADER}{ICONS[icon]} {title}{Styles.RESET}")
        print(f"{Styles.FORM_HEADER}{'~'*40}{Styles.RESET}")

    def _print_menu_option(self, number, description, icon="info", menu_type="main"):
        """Prints a formatted menu option with different styles for different menus."""
        if menu_type == "main":
            style = Styles.MAIN_MENU
        elif menu_type == "sub":
            style = Styles.SUB_MENU
        elif menu_type == "action":
            style = Styles.ACTION_MENU
        else:
            style = Styles.MAIN_MENU
            
        print(f"{style}[{number}] {ICONS[icon]} {description}{Styles.RESET}")

    def _print_section(self, title, icon="info"):
        """Prints a section divider."""
        print(f"\n{Styles.INFO}{ICONS[icon]} {title}{Styles.RESET}")
        print(f"{Styles.INFO}{'-'*50}{Styles.RESET}")

    def _print_success(self, message):
        """Prints a success message."""
        print(f"{Styles.SUCCESS}{ICONS['success']} {message}{Styles.RESET}")

    def _print_error(self, message):
        """Prints an error message."""
        print(f"{Styles.ERROR}{ICONS['error']} {message}{Styles.RESET}")

    def _print_warning(self, message):
        """Prints a warning message."""
        print(f"{Styles.WARNING}{ICONS['warning']} {message}{Styles.RESET}")

    def _print_info(self, message):
        """Prints an info message."""
        print(f"{Styles.INFO}{ICONS['info']} {message}{Styles.RESET}")

    def _print_id_highlight(self, message):
        """Prints autogenerated IDs with special highlighting."""
        print(f"{Styles.ID_HIGHLIGHT}{ICONS['id']} {message}{Styles.RESET}")

    # --- LOGIN FEATURE ---
    def admin_login(self):
        """Handles the admin authentication process."""
        if not self.is_running: 
            self._print_error("Application is currently unavailable due to connection issues.")
            return False

        self.admin_role_id = self.dao.get_role_id_by_name('Admin')
        if self.admin_role_id is None:
            self._print_error("Admin role not found in the system. Please contact system administrator.")
            return False

        self._print_header("HOSPITAL ADMIN PORTAL - SECURE LOGIN", Styles.LOGIN_HEADER, "lock")
        attempts = 3
        while attempts > 0:
            username = input(f"{Styles.INPUT_PROMPT}👤 Username: {Styles.RESET}").strip()
            password = input(f"{Styles.INPUT_PROMPT}🔒 Password: {Styles.RESET}").strip() 
            
            staff_id = self.dao.get_staff_id_by_credentials(username, password, self.admin_role_id)
            
            if staff_id:
                self.logged_in_staff_id = staff_id
                self._print_success(f"Welcome to the Hospital Management System!")
                self._print_id_highlight(f"Logged in as: {self.logged_in_staff_id}")
                return True
            else:
                attempts -= 1
                if attempts > 0:
                    self._print_warning(f"Invalid credentials. {attempts} attempt(s) remaining.")
                else:
                    self._print_error("Maximum login attempts reached. Please contact system administrator.")

        return False
        
    # --- HELPER METHODS ---
    def _generate_unique_id(self, prefix, length=4):
        return prefix + ''.join(random.choices(string.digits, k=length))

    def _get_valid_lookup_id(self, options, prompt_name):
        """Gets a validated ID from the user based on available options."""
        while True:
            self._print_form_header(f"Available {prompt_name} Options", "list")
            
            # Create display numbers starting from 1
            display_options = {}
            option_list = list(sorted(options.items()))
            
            for i, (actual_id, name) in enumerate(option_list, 1):
                display_options[i] = actual_id
                print(f"   {Styles.SUB_MENU}[{i}]{Styles.RESET} - {name}")
            
            if not display_options:
                self._print_error(f"No {prompt_name} options available.")
                return None
                
            user_input = input(f"{Styles.INPUT_PROMPT}🔄 Select {prompt_name} (Enter number 1-{len(display_options)}): {Styles.RESET}").strip()
            try:
                user_choice = int(user_input)
                if user_choice in display_options:
                    selected_id = display_options[user_choice]
                    selected_name = option_list[user_choice-1][1]  # Get the name for display
                    self._print_info(f"Selected: {selected_name}")
                    return selected_id  # Return the actual database ID
                else:
                    self._print_error(f"Invalid selection. Please choose a number between 1 and {len(display_options)}.")
            except ValueError:
                self._print_error("Please enter a valid number.")

    def _validate_credentials_complexity(self, value, is_password=False):
        """Validates the complexity of a username or password."""
        min_len = 6
        max_len = 10 if is_password else sys.maxsize
        
        if not (min_len <= len(value) <= max_len):
            credential_type = "Password" if is_password else "Username"
            self._print_error(f"{credential_type} must be between {min_len} and {max_len if is_password else 'longer'} characters.")
            return False
            
        has_upper = any(c.isupper() for c in value)
        has_lower = any(c.islower() for c in value)
        has_digit = any(c.isdigit() for c in value)
        has_at_symbol = '@' in value
        
        missing_requirements = []
        if not has_upper: missing_requirements.append("one uppercase letter")
        if not has_lower: missing_requirements.append("one lowercase letter")
        if not has_digit: missing_requirements.append("one digit")
        if not has_at_symbol: missing_requirements.append("one '@' symbol")

        if missing_requirements:
            req_str = ", ".join(missing_requirements)
            self._print_error(f"Security Requirements: Must contain {req_str}.")
            return False
            
        return True

    def _get_valid_contact_number(self):
        """Prompts for and validates a contact number to be exactly 10 digits long."""
        while True:
            number_str = input(f"{Styles.INPUT_PROMPT}📞 Contact Number (10 digits): {Styles.RESET}").strip()
            
            if not number_str.isdigit():
                self._print_error("Contact number must contain only numerical digits.")
                continue
            
            if len(number_str) != 10:
                self._print_error("Contact number must be exactly 10 digits.")
                continue
            
            try:
                return int(number_str)
            except ValueError:
                self._print_error("Invalid input format. Please enter numbers only.")

    def _display_staff_results(self, staff_list):
        """Helper to format and display staff details."""
        if not staff_list:
            self._print_info("No staff records found matching your criteria.")
            return

        print(f"\n{Styles.MAIN_HEADER}{'='*140}{Styles.RESET}")
        print(f"{Styles.MAIN_HEADER}| {'ID':<6} | {'Full Name':<20} | {'Role':<15} | {'Qualification':<12} | {'Shift':<6} | {'Location':<15} | {'Contact':<12} | {'Status':<12} |{Styles.RESET}")
        print(f"{Styles.MAIN_HEADER}{'='*140}{Styles.RESET}")
        for staff in staff_list:
            status_icon = "🟢" if staff['AvailabilityStatus'] == 'A' else "🔴"
            status_text = f"{Styles.SUCCESS}Available{Styles.RESET}" if staff['AvailabilityStatus'] == 'A' else f"{Styles.ERROR}Unavailable{Styles.RESET}"
            staff_id_display = f"{Styles.ID_HIGHLIGHT}{staff['StaffId']}{Styles.RESET}"
            print(f"| {staff_id_display:<12} | {staff['FullName']:<20} | {staff['RoleName']:<15} | {staff['Qualification']:<12} | {staff['Shift']:<6} | {staff['DeskLocation']:<15} | {staff['ContactNumber']:<12} | {status_icon} {status_text:<8} |")
        print(f"{Styles.MAIN_HEADER}{'='*140}{Styles.RESET}")
        self._print_info(f"Total Records: {len(staff_list)}")

    def _display_billing_transactions(self, transactions):
        """Helper to format and display billing transactions."""
        if not transactions:
            self._print_info("No billing transactions found.")
            return

        print(f"\n{Styles.MAIN_HEADER}{'='*120}{Styles.RESET}")
        print(f"{Styles.MAIN_HEADER}| {'Transaction ID':<14} | {'Patient ID':<12} | {'Staff ID':<10} | {'Date':<12} | {'Service':<25} | {'Amount':<10} |{Styles.RESET}")
        print(f"{Styles.MAIN_HEADER}{'='*120}{Styles.RESET}")
        for transaction in transactions:
            trans_id = f"{Styles.ID_HIGHLIGHT}{transaction['TransactionId']}{Styles.RESET}"
            
            # Format date properly
            if isinstance(transaction['TransactionDate'], datetime):
                date_str = transaction['TransactionDate'].strftime('%Y-%m-%d')
            else:
                date_str = str(transaction['TransactionDate'])[:10]
            
            print(f"| {trans_id:<20} | {transaction['PatientId']:<12} | {transaction['StaffId']:<10} | {date_str:<12} | {transaction['ServiceDescription']:<25} | Rs{transaction['Amount']:<8.2f} |")
        print(f"{Styles.MAIN_HEADER}{'='*120}{Styles.RESET}")
        self._print_info(f"Total Transactions: {len(transactions)}")

    def _display_income_summary(self, income_data):
        """Helper to display hospital income summary."""
        print(f"\n{Styles.MAIN_HEADER}{'='*80}{Styles.RESET}")
        print(f"{Styles.MAIN_HEADER}| {'INCOME SUMMARY':<76} |{Styles.RESET}")
        print(f"{Styles.MAIN_HEADER}{'='*80}{Styles.RESET}")
        
        print(f"| {Styles.SUCCESS}💰 TOTAL INCOME:{Styles.RESET} {'Rs ' + str(income_data['total_income']):<60} |")
        print(f"| {Styles.INFO}📊 Total Transactions:{Styles.RESET} {str(income_data['total_transactions']):<53} |")
        print(f"| {Styles.MAIN_HEADER}{'-'*78}{Styles.RESET}")
        print(f"| {Styles.WARNING}📅 TODAY'S INCOME:{Styles.RESET} {'Rs ' + str(income_data['today_income']):<57} |")
        print(f"| {Styles.INFO}📊 Today's Transactions:{Styles.RESET} {str(income_data['today_transactions']):<50} |")
        print(f"| {Styles.MAIN_HEADER}{'-'*78}{Styles.RESET}")
        print(f"| {Styles.WARNING}📅 THIS MONTH'S INCOME:{Styles.RESET} {'Rs ' + str(income_data['month_income']):<52} |")
        print(f"| {Styles.INFO}📊 Month's Transactions:{Styles.RESET} {str(income_data['month_transactions']):<50} |")
        print(f"{Styles.MAIN_HEADER}{'='*80}{Styles.RESET}")

    # --- STAFF MANAGEMENT LOGIC ---
    
    def create_staff_login(self):
        """Guided process to add a new staff member, including the validated ContactNumber."""
        self._print_header("NEW STAFF REGISTRATION", Styles.STAFF_HEADER, "add")
        
        staff_data = {}
        
        # 1. Gather basic details and credentials
        staff_data['FullName'] = input(f"{Styles.INPUT_PROMPT}👤 Full Name: {Styles.RESET}").strip()
        
        self._print_form_header("Credential Setup", "key")
        while True:
            username = input(f"{Styles.INPUT_PROMPT}💻 Username: {Styles.RESET}").strip()
            if self._validate_credentials_complexity(username, is_password=False):
                staff_data['UserName'] = username
                break

        while True:
            password = input(f"{Styles.INPUT_PROMPT}🔑 Password (6-10 chars): {Styles.RESET}").strip()
            if self._validate_credentials_complexity(password, is_password=True):
                staff_data['Password'] = password
                break
        
        # 2. Get Contact Number
        staff_data['ContactNumber'] = self._get_valid_contact_number()
        
        # 3. Get Role (Filtered)
        self._print_form_header("Role Assignment", "admin")
        staff_roles = self.dao.get_lookup_options('Role', 'RoleId', 'RoleName', role_filter=True)
        if not staff_roles:
            self._print_error("No valid staff roles available in the system.")
            return
        staff_data['RoleId'] = self._get_valid_lookup_id(staff_roles, "Staff Role")
        selected_role_name = staff_roles.get(staff_data['RoleId'])
        
        # 4. Determine prefix and Generate Staff ID
        role_prefix_map = {"Doctor": "D", "Lab Technician": "L", "Receptionist": "R", "Pharmacist": "P"}
        prefix = role_prefix_map.get(selected_role_name, "S")
        staff_data['StaffId'] = self.dao.generate_next_staff_id(prefix=prefix, base_id=101)
        
        if not staff_data['StaffId']:
            self._print_error("Unable to generate Staff ID. Please try again.")
            return
        self._print_id_highlight(f"Assigned Staff ID: {staff_data['StaffId']}")
        
        # 5. Get Department - NOW FILTERED BY ROLE
        self._print_form_header("Department Information", "department")
        self._print_info(f"Available departments for {selected_role_name}:")
        
        # Get role-specific departments
        dept_options = self.dao.get_departments_by_role(selected_role_name)
        
        if not dept_options:
            self._print_warning(f"No departments found for {selected_role_name}. Please contact administrator.")
            return
            
        staff_data['DepartmentId'] = self._get_valid_lookup_id(dept_options, "Department")
        
        # 6. Get other generic staff details
        staff_data['Qualification'] = input(f"{Styles.INPUT_PROMPT}🎓 Qualification (e.g., B.Sc, M.D.): {Styles.RESET}").strip()
        staff_data['Shift'] = input(f"{Styles.INPUT_PROMPT}⏰ Shift Schedule (e.g., Day, Night): {Styles.RESET}").strip()
        staff_data['DeskLocation'] = input(f"{Styles.INPUT_PROMPT}📍 Location: {Styles.RESET}").strip()
        
        # 7. Handle Doctor-specific fields
        is_doctor = selected_role_name == 'Doctor'
        if is_doctor:
            self._print_sub_header("DOCTOR SPECIFIC DETAILS", "doctor")
            doctor_data = {'StaffId': staff_data['StaffId']}
            spec_options = self.dao.get_lookup_options('Specialization', 'SpecializationId', 'SpecializationName')
            doctor_data['SpecializationId'] = self._get_valid_lookup_id(spec_options, "Medical Specialization")
            while True:
                try:
                    fee = float(input(f"{Styles.INPUT_PROMPT}💰 Consultation Fee: {Styles.RESET}").strip())
                    doctor_data['ConsultationFee'] = fee
                    break
                except ValueError:
                    self._print_error("Please enter a valid amount.")
            doctor_data['RoomLocation'] = input(f"{Styles.INPUT_PROMPT}🚪 Consultation Room: {Styles.RESET}").strip()

        # 8. Insert into Database
        self._print_form_header("Saving Information", "database")
        if self.dao.insert_new_staff(staff_data):
            if is_doctor:
                if self.dao.insert_new_doctor_details(doctor_data):
                    self._print_success(f"Dr. {staff_data['FullName']} (ID: {staff_data['StaffId']}) has been registered!")
                else:
                    self._print_warning("Staff registered, but doctor details could not be saved.")
            else:
                self._print_success(f"{staff_data['FullName']} (ID: {staff_data['StaffId']}) has been registered!")
        else:
            self._print_error("Registration failed. Please check your input and try again.")

    def view_all_staff(self):
        """Displays all staff members."""
        self._print_header("COMPLETE STAFF DIRECTORY", Styles.STAFF_HEADER, "staff")
        staff_data = self.dao.get_staff_details(search_type='all')
        self._display_staff_results(staff_data)

    def view_single_staff(self):
        """Allows viewing staff by ID, Name, or Role."""
        self._print_header("STAFF SEARCH", Styles.SEARCH_HEADER, "search")
        self._print_menu_option("1", "Search by Staff ID", "id", "action")
        self._print_menu_option("2", "Search by Full Name", "staff", "action")
        
        choice = input(f"{Styles.INPUT_PROMPT}🔄 Select search method: {Styles.RESET}").strip()
        staff_data = []
        
        if choice == '1':
            staff_id = input(f"{Styles.INPUT_PROMPT}🆔 Enter Staff ID: {Styles.RESET}").strip().upper()
            staff_data = self.dao.get_staff_details(search_param=staff_id, search_type='id')
        elif choice == '2':
            full_name = input(f"{Styles.INPUT_PROMPT}👤 Enter Full Name: {Styles.RESET}").strip()
            staff_data = self.dao.get_staff_details(search_param=full_name, search_type='name')
            if not full_name: return
        else:
            self._print_error("Invalid selection. Please try again.")
            return

        self._display_staff_results(staff_data)

    def handle_staff_update(self):
        """Handles updating staff details and availability."""
        self._print_header("STAFF RECORD UPDATE", Styles.STAFF_HEADER, "edit")
        staff_id = input(f"{Styles.INPUT_PROMPT}🆔 Enter Staff ID to update: {Styles.RESET}").strip().upper()
        
        if not self.dao.check_staff_id_exists(staff_id):
            self._print_error(f"Staff ID '{staff_id}' not found in the system.")
            return

        self._print_form_header("Update Options", "update")
        self._print_menu_option("1", "Update Basic Information", "edit", "action")
        self._print_menu_option("2", "Update Availability Status", "shift", "action")
        
        choice = input(f"{Styles.INPUT_PROMPT}🔄 Select update type: {Styles.RESET}").strip()
        
        if choice == '1':
            update_data = {}
            self._print_form_header("Enter new values (press Enter to keep current value)", "edit")
            
            new_name = input(f"{Styles.INPUT_PROMPT}👤 New Full Name: {Styles.RESET}").strip()
            if new_name:
                update_data['FullName'] = new_name
            
            new_qualification = input(f"{Styles.INPUT_PROMPT}🎓 New Qualification: {Styles.RESET}").strip()
            if new_qualification:
                update_data['Qualification'] = new_qualification
                
            new_shift = input(f"{Styles.INPUT_PROMPT}⏰ New Shift: {Styles.RESET}").strip()
            if new_shift:
                update_data['Shift'] = new_shift
                
            new_location = input(f"{Styles.INPUT_PROMPT}📍 New Location: {Styles.RESET}").strip()
            if new_location:
                update_data['DeskLocation'] = new_location
                
            new_contact = input(f"{Styles.INPUT_PROMPT}📞 New Contact (10 digits): {Styles.RESET}").strip()
            if new_contact:
                if len(new_contact) == 10 and new_contact.isdigit():
                    update_data['ContactNumber'] = int(new_contact)
                else:
                    self._print_warning("Contact number must be 10 digits. Field not updated.")

            if update_data:
                self._print_form_header("Applying Updates", "database")
                if self.dao.update_staff_details(staff_id, update_data):
                    self._print_success(f"Staff record for {staff_id} has been updated successfully.")
                else:
                    self._print_error(f"Update failed for Staff ID {staff_id}.")
            else:
                self._print_info("No changes were made.")
                
        elif choice == '2':
            self.update_staff_availability_internal(staff_id)
        else:
            self._print_error("Invalid selection.")
            
    def update_staff_availability_internal(self, staff_id):
        """Internal function to handle availability update after ID validation."""
        self._print_sub_header("AVAILABILITY UPDATE", "shift")
        availability_options = {'A': '🟢 Available', 'N': '🔴 Not Available'}
        
        while True:
            self._print_form_header("Current Availability Status", "info")
            for key, value in availability_options.items():
                print(f"   {Styles.ACTION_MENU}[{key}]{Styles.RESET} - {value}")
                
            choice = input(f"{Styles.INPUT_PROMPT}🔄 Select new status (A/N): {Styles.RESET}").strip().upper()
            
            if choice in availability_options:
                new_status = choice 
                break
            else:
                self._print_error("Please enter 'A' for Available or 'N' for Not Available.")

        self._print_form_header("Updating Status", "database")
        if self.dao.update_staff_availability(staff_id, new_status):
            status_text = "Available" if new_status == 'A' else "Not Available"
            self._print_success(f"{staff_id} is now marked as {status_text}.")
        else:
            self._print_error(f"Failed to update availability for {staff_id}.")
            
    def delete_staff_record(self):
        """Deletes a staff record based on Staff ID."""
        self._print_header("STAFF RECORD DELETION", Styles.STAFF_HEADER, "delete")
        staff_id = input(f"{Styles.INPUT_PROMPT}🆔 Enter Staff ID to delete: {Styles.RESET}").strip().upper()

        if not self.dao.check_staff_id_exists(staff_id):
            self._print_error(f"Staff ID '{staff_id}' not found in the system.")
            return
            
        self._print_warning(f"CRITICAL ACTION: You are about to permanently delete Staff ID {staff_id}")
        self._print_warning("This action cannot be undone!")
        confirm = input(f"{Styles.ERROR}🔴 Type 'CONFIRM' to proceed: {Styles.RESET}").strip().upper()
        
        if confirm == 'CONFIRM':
            self._print_form_header("Processing Deletion", "database")
            if self.dao.delete_staff_record(staff_id): 
                self._print_success(f"Staff record {staff_id} has been permanently deleted.")
            else:
                self._print_error(f"Deletion failed. Please check system constraints.")
        else:
            self._print_success("Deletion cancelled. No changes were made.")

    # --- BILLING LOGIC ---
    def log_billing_transaction(self):
        """Allows Admin to log a financial transaction."""
        self._print_header("BILLING TRANSACTION", Styles.BILLING_HEADER, "money")
        if not self.logged_in_staff_id:
            self._print_error("Session error. Please log in again.")
            return

        transaction_data = {}
        transaction_id = self._generate_unique_id('BIL')
        transaction_data['TransactionId'] = transaction_id
        self._print_id_highlight(f"Generated Transaction ID: {transaction_id}")
        
        patient_id = input(f"{Styles.INPUT_PROMPT}👤 Patient ID: {Styles.RESET}").strip().upper()
        if not self.dao.check_patient_id_exists(patient_id):
             self._print_error("Patient ID not found in the system.")
             return
        transaction_data['PatientId'] = patient_id
        
        transaction_data['StaffId'] = self.logged_in_staff_id 
        transaction_data['TransactionDate'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        transaction_data['ServiceDescription'] = input(f"{Styles.INPUT_PROMPT}📝 Service Description: {Styles.RESET}").strip()
        
        while True:
            try:
                amount = float(input(f"{Styles.INPUT_PROMPT}💵 Amount: {Styles.RESET}").strip())
                transaction_data['Amount'] = amount
                break
            except ValueError:
                self._print_error("Please enter a valid amount.")

        self._print_form_header("Recording Transaction", "database")
        if self.dao.log_billing_transaction(transaction_data):
            self._print_success(f"Transaction {transaction_data['TransactionId']} recorded successfully.")
            self._print_info(f"Date: {transaction_data['TransactionDate']}")
            self._print_info(f"Amount: Rs{transaction_data['Amount']:.2f}")
        else:
            self._print_error("Failed to record transaction. Please try again.")

    def view_billing_transactions(self):
        """Displays all billing transactions."""
        self._print_header("ALL BILLING TRANSACTIONS", Styles.BILLING_HEADER, "transaction")
        transactions = self.dao.get_all_billing_transactions()
        self._display_billing_transactions(transactions)

    def view_hospital_income(self):
        """Displays hospital income summary."""
        self._print_header("HOSPITAL INCOME SUMMARY", Styles.BILLING_HEADER, "income")
        income_data = self.dao.get_hospital_income_summary()
        self._display_income_summary(income_data)
            
    # --- SUB-MENUS ---

    def run_staff_management_menu(self):
        """Displays the Staff Management menu loop."""
        while True:
            self._print_header("STAFF MANAGEMENT PORTAL", Styles.STAFF_HEADER, "staff")
            self._print_menu_option("1", "View All Staff", "view", "sub")
            self._print_menu_option("2", "Add New Staff", "add", "sub")
            self._print_menu_option("3", "Search Staff", "search", "sub")
            self._print_menu_option("4", "Update Staff Records", "edit", "sub")
            self._print_menu_option("5", "Delete Staff", "delete", "sub")
            self._print_menu_option("6", "Back to Main Menu", "back", "sub")

            choice = input(f"{Styles.INPUT_PROMPT}🔄 Enter your choice: {Styles.RESET}").strip()

            if choice == '1':
                self.view_all_staff()
            elif choice == '2':
                self.create_staff_login() 
            elif choice == '3':
                self.view_single_staff()
            elif choice == '4':
                self.handle_staff_update()
            elif choice == '5':
                self.delete_staff_record()
            elif choice == '6':
                self._print_info("Returning to Main Menu...")
                break
            else:
                self._print_error("Invalid selection. Please choose from the menu options.")

    def run_billing_management_menu(self):
        """Displays the Billing Management menu loop."""
        while True:
            self._print_header("BILLING MANAGEMENT PORTAL", Styles.BILLING_HEADER, "money")
            self._print_menu_option("1", "Log New Transaction", "add", "sub")
            self._print_menu_option("2", "View All Transactions", "view", "sub")
            self._print_menu_option("3", "View Income Summary", "income", "sub")
            self._print_menu_option("4", "Back to Main Menu", "back", "sub")

            choice = input(f"{Styles.INPUT_PROMPT}🔄 Enter your choice: {Styles.RESET}").strip()

            if choice == '1':
                self.log_billing_transaction()
            elif choice == '2':
                self.view_billing_transactions()
            elif choice == '3':
                self.view_hospital_income()
            elif choice == '4':
                self._print_info("Returning to Main Menu...")
                break
            else:
                self._print_error("Invalid selection. Please choose from the menu options.")

    # --- MAIN ADMIN MENU ---

    def run_main_menu(self):
        """Displays the main Admin menu loop with updated numbers."""
        while True:
            self._print_header("HOSPITAL MANAGEMENT SYSTEM", Styles.MAIN_HEADER, "hospital")
            self._print_header("ADMIN PORTAL", Styles.ADMIN_HEADER, "admin")
            self._print_menu_option("1", "Staff Management", "staff", "main")
            self._print_menu_option("2", "Billing Transactions", "money", "main")
            self._print_menu_option("3", "Exit System", "exit", "main")

            choice = input(f"{Styles.INPUT_PROMPT}🔄 Enter your choice: {Styles.RESET}").strip()

            if choice == '1':
                self.run_staff_management_menu()
            elif choice == '2':
                self.run_billing_management_menu()
            elif choice == '3':
                self._print_header("Thank you for using Hospital Management System", Styles.MAIN_HEADER, "hospital")
                self._print_success("Secure Logout Completed")
                break
            else:
                self._print_error("Please select a valid option from the menu.")

# =========================================================
# MAIN EXECUTION
# =========================================================
if __name__ == "__main__":
    try:
        admin_system = AdminService()
        admin_system._print_system_startup()
        if admin_system.admin_login():
            admin_system.run_main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{Styles.WARNING}System interrupted by user. Goodbye!{Styles.RESET}")
    except Exception as e:
        print(f"\n{Styles.ERROR}Unexpected error: {e}{Styles.RESET}")