import os
import pymongo
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pathlib import Path

raiz_projeto = Path(__file__).resolve().parent.parent.parent

caminho_env = raiz_projeto / "docs" / "docker" / ".env"
load_dotenv(caminho_env)

class DatabaseConnections:
    @staticmethod
    def get_mongo_stage():
        """Retorna a conexão com o banco de dados Stage (MongoDB)"""
        host = os.getenv('HOST_MONGO')
        port = os.getenv('PORT_MONGO')
        user = os.getenv('USER_DB')
        pwd = os.getenv('PWD_DB')
        
        uri = f"mongodb://{user}:{pwd}@{host}:{port}/"
        client = pymongo.MongoClient(uri)
        return client["stage"]

    @staticmethod
    def get_pg_dw():
        """Retorna a engine do Data Warehouse (PostgreSQL)"""
        host = os.getenv('HOST_DW')
        port = os.getenv('PORT_DW_INTERNAL')
        user = os.getenv('USER_DW')
        pwd = os.getenv('PWD_DW')
        db_name = os.getenv('DB_NAME_DW')
        
        engine_url = f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db_name}"
        return create_engine(engine_url)

    @staticmethod
    def get_pg_erp():
        """Retorna a engine do banco de dados de Produção do ERP """
        host = os.getenv('HOST_ERP')
        port = os.getenv('PORT_ERP_INTERNAL')
        user = os.getenv('USER_ERP')
        pwd = os.getenv('PWD_ERP')
        db_name = os.getenv('DB_NAME_ERP')
        
        engine_url = f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db_name}"
        return create_engine(engine_url)