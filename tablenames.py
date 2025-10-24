import sqlite3

def inspect_database(db_file):
    """
    Connects to an SQLite database and prints the table names and their columns.

    Args:
        db_file (str): The path to the SQLite database file.
    """
    try:
        # Connect to the SQLite database
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        print(f"--- Successfully connected to {db_file} ---")

        # Get all table names from the database
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        if not tables:
            print("\nNo tables found in this database.")
            return

        print("\nDatabase Tables and Columns:")
        # Iterate over each table
        for table_name_tuple in tables:
            table_name = table_name_tuple[0]
            print(f"\n## Table: {table_name}")

            # Get column information for the current table
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()

            # Print each column name
            for column in columns:
                # The column name is the second item in the returned tuple (index 1)
                print(f"  - {column[1]}")

    except sqlite3.Error as e:
        print(f"Database error: {e}")
    finally:
        # Close the connection
        if conn:
            conn.close()
            print("\n--- Connection closed ---")

# --- Main execution ---
# --- Main execution ---
if __name__ == "__main__":
    # Now it will look for the file in the same folder as the script.
    database_file = "feedback.db"
    inspect_database(database_file)