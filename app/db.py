import time
import mysql.connector
from mysql.connector import pooling
from mysql.connector.errors import PoolError
import os
class DatabaseConnection:
    _instance = None
    _pool = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            
            # Intento de conexión resiliente (Ideal para Docker Compose)
            for i in range(10):
                try:
                    cls._pool = pooling.MySQLConnectionPool(
                        pool_name="hotel_pool",
                        pool_size=5,
                        host=os.getenv('DB_HOST', 'db'),
                        database=os.getenv('DB_NAME', 'hotel'),
                        user=os.getenv('DB_USER', 'root'),
                        password=os.getenv('DB_PASS', '200999')
                    )
                    print("✅ Conexión a MySQL establecida exitosamente.")
                    break
                except Exception as e:
                    print(f"⏳ Intento {i+1}: La base de datos no está lista aún. Error: {e}. Reintentando en 3s...")
                    time.sleep(3)
            
            # Si después de 10 intentos el pool sigue siendo None, alertamos
            if cls._pool is None:
                print("❌ CRÍTICO: No se pudo establecer conexión con MySQL tras 10 intentos.")
                
        return cls._instance

    def get_connection(self):
        # 1. Escudo si la base de datos nunca se conectó
        if self._pool is None:
            print("⚠️ Error: El pool de conexiones no está inicializado.")
            return None
            
        # 2. Escudo por si se agotan las 5 conexiones del Pool (Overload)
        try:
            return self._pool.get_connection()
        except PoolError as e:
            print(f"⚠️ Error de Pool: Se agotaron las conexiones disponibles. {e}")
            return None
        except Exception as e:
            print(f"⚠️ Error inesperado al obtener conexión: {e}")
            return None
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