
from db import get_connection

try:
    connection = get_connection()

    if connection.is_connected():
        print("MySQL Connected Successfully!")

    connection.close()

except Exception as e:
    print("Database Connection Failed:", e)
