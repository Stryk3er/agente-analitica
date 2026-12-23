import os                                  # para leer variables del sistema
from dotenv import load_dotenv             # para cargar el archivo .env
from sqlalchemy import create_engine       # para conectarse a la base
import pandas as pd                        # para manejar el resultado como tabla

load_dotenv()                              # lee el .env y carga DB_URL
db_url = os.getenv("DB_URL")               # toma el valor de DB_URL

engine = create_engine(db_url)             # crea la conexión
resultado = pd.read_sql("SELECT COUNT(*) AS pedidos FROM model.fact_pedidos", engine)

print(resultado)