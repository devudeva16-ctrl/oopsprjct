# Assuming this import is correct for your project structure
# This class (DBConnection) was not provided, but the logic below assumes
# it returns a valid connection and cursor.
from db.dbconnection import DBConnection

class UserDAOImpl:
    def __init__(self):
        # Corrected from _init_
        # Assuming get__instance() is your method name
        self.conn = DBConnection.get__instance() 
        self.cursor = self.conn.cursor()

    def register_user(self, username, password, role_id):
        """
        Registers a new user (e.g., Patient) with an auto-generated ID.
        """
        prefix = "U"
        base_id = 101
        
        try:
            # Query to get all user IDs
            selec_query = "SELECT user_id FROM tbluser"
            self.cursor.execute(selec_query)
            res = self.cursor.fetchall()
            
            id_numbers = []
            for (user_id,) in res: # Unpack the tuple
                if user_id and user_id.startswith(prefix):
                    try:
                        # Get the numeric part (e.g., "101" from "U101")
                        num_part = user_id.lstrip(prefix)
                        if num_part.isdigit():
                            id_numbers.append(int(num_part))
                    except ValueError:
                        pass # Ignore malformed IDs

            # --- Corrected Logic ---
            if not id_numbers: # This is the correct check (list is empty)
                next_id_num = base_id
            else:
                # Find the max ID and increment it
                max_user_id = max(id_numbers)
                next_id_num = max_user_id + 1
            
            # Construct the new user_id
            user_id = f"{prefix}{next_id_num}"
            
            # --- Insert the new user ---
            query = "INSERT INTO tbluser (user_id, username, password, role_id) VALUES (%s, %s, %s, %s)"
            self.cursor.execute(query, (user_id, username, password, role_id))
            self.conn.commit()
            
            print(f"Registration Successful! New User ID: {user_id}")
            return user_id # Return the newly created ID
            
        except Exception as err:
            print(f"Error during user registration: {err}")
            self.conn.rollback()
            return None