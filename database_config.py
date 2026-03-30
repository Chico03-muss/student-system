import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'port': 3306
}

def test_connection():
    """Test if MySQL is reachable"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)  # ← INDENT THIS
        if connection.is_connected():                      # ← INDENT THIS
            print("✓ MySQL is running and accessible")
            connection.close()
            return True
    except mysql.connector.Error as e:                     # ← INDENT THIS
        print(f"✗ MySQL connection failed: {e}")          # ← INDENT THIS
        return False                                       # ← INDENT THIS

def get_connection(database=None):
    """Get a database connection"""
    config = DB_CONFIG.copy()
    if database:
        config['database'] = database
    return mysql.connector.connect(**config)

# Test the connection
if __name__ == "__main__":
    test_connection()