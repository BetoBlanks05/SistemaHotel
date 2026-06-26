import time
import mysql.connector
from mysql.connector import pooling
import os

class DatabaseConnection:
    _instance = None
    _pool = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            
            for i in range(10):
                try:
                    cls._pool = mysql.connector.pooling.MySQLConnectionPool(
                        pool_name="hotel_pool",
                        pool_size=5,
                        host=os.getenv('DB_HOST', 'db'),
                        database=os.getenv('DB_NAME', 'hotel'),
                        user=os.getenv('DB_USER', 'root'),
                        password=os.getenv('DB_PASS', '200999')
                    )
                    print("Conexión a MySQL establecida exitosamente.")
                    break
                except Exception as e:
                    print(f"Intento {i+1}: La base de datos no está lista aún. Reintentando en 3s...")
                    time.sleep(3)
        return cls._instance

    def get_connection(self):
        return self._pool.get_connection()