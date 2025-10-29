import mysql.connector
from configparser import ConfigParser

# Function to read the configuration file
def read_db_config(filename='db_config.ini', section='mysql'):
    """Read database configuration details from the ini file."""
    parser = ConfigParser()
    parser.read(filename)

    db_config = {}
    if parser.has_section(section):
        items = parser.items(section)
        for item in items:
            db_config[item[0]] = item[1]
    else:
        raise Exception(f'Section {section} not found in the {filename} file')
    
    return db_config

def connect_db():
    """Establishes a connection to the MySQL database."""
    db_config = read_db_config()
    conn = None
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"Error connecting to MySQL: {err}")
        if conn and conn.is_connected():
            conn.close()
        return None

# Simple test connection (optional, good for debugging)
if __name__ == '__main__':
    conn = connect_db()
    if conn:
        print("Successfully connected to the database!")
        conn.close()
    else:
        print("Failed to connect to the database.")
