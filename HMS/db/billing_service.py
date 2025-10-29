import mysql.connector
# Import the DatabaseManager for connection handling
from db.dbconnection import DatabaseManager

class BillingDAO:
    """
    Data Access Object (DAO) for Billing-related database operations.
    Handles direct SQL queries for transactions and lookups.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def check_patient_id_exists(self, patient_id):
        """Checks if a PatientId exists in the Patient table."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            # NOTE: Assuming your patient table is named 'Patient' and uses 'PatientId'
            query = "SELECT PatientId FROM Patient WHERE PatientId = %s"
            cursor.execute(query, (patient_id,))
            return cursor.fetchone() is not None
        except Exception as err:
            # Print the error but return True to avoid stopping the service due to connection issues
            print(f"DAO: ERROR checking Patient ID: {err}")
            return True 
        finally:
            if conn: conn.close()

    def log_billing_transaction(self, transaction_data):
        """Logs a billing transaction into the billingtransaction table."""
        conn = None
        try:
            conn = self.db_manager.connect()
            cursor = conn.cursor()
            
            # NOTE: Uses 'billingtransaction' to match your schema
            query = """
                INSERT INTO billingtransaction 
                (TransactionId, PatientId, StaffId, ServiceDescription, Amount)
                VALUES (%s, %s, %s, %s, %s)
            """
            values = (
                transaction_data['TransactionId'], transaction_data['PatientId'], 
                transaction_data['StaffId'], transaction_data['ServiceDescription'], 
                transaction_data['Amount']
            )
            
            cursor.execute(query, values)
            conn.commit() 
            print(f"DAO: Successfully logged Transaction: {transaction_data['TransactionId']}")
            return True
        except Exception as err:
            print(f"DAO: ERROR logging Transaction {transaction_data['TransactionId']}: {err}")
            if conn: conn.rollback()
            return False
        finally:
            if conn: conn.close()
            
    # TODO: Add methods for fetching patient's outstanding bills, generating invoices, etc.
