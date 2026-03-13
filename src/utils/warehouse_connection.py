from dotenv import load_dotenv
import os

load_dotenv()

SERVER = os.getenv("SERVER")

DATABASE = os.getenv("DATABASE")

import sqlalchemy as sa
import pandas as pd

def warehouse_connection(query):

   server = SERVER
   database = DATABASE
   connection_string = ('DRIVER={ODBC Driver 17 for SQL Server};SERVER='+server+
                     ';DATABASE='+database+
                     ';ENCRYPT=no;TRUSTED_CONNECTION=yes;'
      )
   connection_url = sa.engine.URL.create(
      "mssql+pyodbc",
      query=dict(odbc_connect=connection_string)
      )
   engine = sa.create_engine(connection_url, fast_executemany= True)
   query = query
   df = pd.read_sql(query, engine)

   return df