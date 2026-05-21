# Conexion a SQL Server
import pyodbc

SERVER   = "WNB000251COL"
DATABASE = "primeGymDB"

CONNECTION_STRING = (
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"Trusted_Connection=yes;"
)

def get_connection():
    # Retorna una conexion activa a SQL Server
    return pyodbc.connect(CONNECTION_STRING)