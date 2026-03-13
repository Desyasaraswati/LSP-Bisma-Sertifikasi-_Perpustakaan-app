import mysql.connector

def get_db_connection():
    try:
        db = mysql.connector.connect(
            host="localhost",
            user="root",   
            password="",     
            database="db_perpustakaan"
        )
        return db
    except mysql.connector.Error as err:
        print(f"Error Koneksi Database: {err}")
        return None