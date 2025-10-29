import sys
import os

# Set up the Python path to allow imports from subdirectories (dao, service, db)
# This is crucial for running modular applications
# Note: You may need to adjust this depending on how you run the script, 
# but generally, adding the parent directory works well.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.dirname(__file__)))


# Import the core service layers.
# The previous step's code (with AdminService, AdminDAO, etc.) should be in admin_service.py
try:
    from admin_service import AdminService
    # If you implement other services (e.g., BillingService, DoctorService), import them here:
    # from service.billing_service import BillingService
except ImportError as e:
    # If admin_service.py is not in the expected location, this error triggers.
    print(f"🚨 Fatal Error: Could not import the AdminService module.")
    print(f"Please ensure the file containing AdminService (your big Python file) is named 'admin_service.py' and is in the correct directory.")
    print(f"Details: {e}")
    sys.exit(1)


# =========================================================
# APPLICATION ENTRY
# =========================================================
def main():
    """
    The main function to initialize and run the hospital management application.
    Currently, it only initiates the Admin login process and runs the main menu.
    """
    print("\n=================================================")
    print("      🏥 Hospital Management System Startup")
    print("=================================================")
    
    # 1. Initialize the Admin Service
    admin_app = AdminService()
    
    if not admin_app.is_running:
        print("\nApplication cannot proceed due to initialization error. Exiting.")
        return

    # 2. Handle Login and Main Menu Delegation
    if admin_app.admin_login():
        # **FIXED:** Calling the new top-level menu function
        admin_app.run_main_menu()
    
    # 3. Clean up 
    print("Application shutdown complete.")


if __name__ == '__main__':
    main()