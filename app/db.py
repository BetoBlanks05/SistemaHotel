import os
import time
import threading
import mysql.connector
from mysql.connector import pooling
from mysql.connector.errors import PoolError

class DatabaseConnection:
    _instance = None
    _lock = threading.Lock()
    _pool = None

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(DatabaseConnection, cls).__new__(cls)
                    cls._instance._inicializar_pool()
        return cls._instance

    def _inicializar_pool(self):
        for i in range(10):
            try:
                self._pool = pooling.MySQLConnectionPool(
                    pool_name="hotel_pool",
                    pool_size=10,  # Incrementado para soportar mayor concurrencia con las 300 habitaciones
                    host=os.getenv('DB_HOST', 'db'),
                    database=os.getenv('DB_NAME', 'hotel'),
                    user=os.getenv('DB_USER', 'root'),
                    password=os.getenv('DB_PASS', '200999')
                )
                print("Pool de conexiones de base de datos inicializado exitosamente.")
                return
            except Exception as e:
                print(f"Intento {i+1}/10: Base de datos no disponible. Reintentando en 3s... Error: {e}")
                time.sleep(3)
        
        print("No se pudo establecer conexión con MySQL tras 10 intentos.")

    def get_connection(self):
        if not self._pool:
            return None
        try:
            return self._pool.get_connection()
        except PoolError as e:
            print(f"Error de Pool: Se agotaron las conexiones disponibles. {e}")
            return None
        except Exception as e:
            print(f"Error inesperado al obtener conexión: {e}")
            return None