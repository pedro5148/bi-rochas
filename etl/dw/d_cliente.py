import os
import pandas as pd
import duckdb
import pymongo
from sqlalchemy import create_engine
from datetime import datetime
from dotenv import load_dotenv

caminho_env = "/home/${USER}/Projetos/rochas/docs/docker/.env"
load_dotenv(caminho_env)

print(f"DEBUG: Porta carregada do .env: {os.getenv('PORT_DW')}")

class ETLDimensaoCliente:
    def __init__(self):
        self.mongo_client = pymongo.MongoClient(f"mongodb://{os.getenv('USER_DB')}:{os.getenv('PWD_DB')}@localhost:27017/")
        self.db_stage = self.mongo_client["stage"]
        
        self.pg_engine = create_engine(f"postgresql+psycopg2://{os.getenv('USER_DW')}:{os.getenv('PWD_DW')}@localhost:{os.getenv('PORT_DW')}/rochas_dw")
        
        self.df_cliente = None
        self.df_municipio = None
        self.df_estado = None
        self.df_dimensao_final = None

    def extract(self):
        """1. Extração: Puxa os dados brutos do NoSQL para a memória (Pandas)"""
        print("1. Extraindo dados do MongoDB (Staging)...")
        
        self.df_cliente = pd.DataFrame(list(self.db_stage["stg_erp_cliente"].find({}, {"_id": 0})))
        self.df_municipio = pd.DataFrame(list(self.db_stage["stg_erp_municipio"].find({}, {"_id": 0})))
        self.df_estado = pd.DataFrame(list(self.db_stage["stg_erp_estado"].find({}, {"_id": 0})))
        
        print(f"   -> Extraídos: {len(self.df_cliente)} clientes, {len(self.df_municipio)} municípios, {len(self.df_estado)} estados.")

    def transform(self):
        """2. Transformação: Cruza os dados em memória usando DuckDB"""
        print("2. Cruzando tabelas em memória com DuckDB...")
        
        df_cliente = self.df_cliente
        df_municipio = self.df_municipio
        df_estado = self.df_estado

        query = """
            SELECT 
                ROW_NUMBER() OVER() AS sk_cliente,
                cli.cli_iduni::VARCHAR AS cd_cliente_erp,
                cli.cli_nm AS no_razao_social,
                mun.mun_nm AS no_cidade,
                est.est_sg AS sg_estado,
                CASE
                    WHEN est.est_sg = 'EX' THEN 'Mercado Externo'
                    ELSE 'Mercado Interno'
                END AS no_mercado,
                CURRENT_TIMESTAMP AS dt_atualizacao

            FROM self.df_cliente AS cli
            LEFT JOIN self.df_municipio mun ON cli.cli_iduni_mun = mun.mun_iduni
            LEFT JOIN self.df_estado est ON mun.mun_iduni_est = est.est_iduni
        """
        
        self.df_dimensao_final = duckdb.query(query).to_df()
        
        self.df_dimensao_final['no_razao_social'] = self.df_dimensao_final['no_razao_social'].str.upper()
        self.df_dimensao_final['no_cidade'] = self.df_dimensao_final['no_cidade'].str.upper()

    def load(self):
        """3. Carga: Envia a dimensão lapidada para o PostgreSQL"""
        print("3. Carregando dados na tabela 'd_cliente' do Data Warehouse...")
        
        try:
            self.df_dimensao_final.to_sql(
                name='d_cliente',
                schema='public',
                con=self.pg_engine,
                if_exists='append',
                index=False
            )
            print(f"✅ Sucesso! {len(self.df_dimensao_final)} clientes inseridos no PostgreSQL.")
            
        except Exception as e:
            print(f"❌ Erro ao carregar no DW: {e}")

if __name__ == "__main__":
    etl = ETLDimensaoCliente()
    etl.extract()
    etl.transform()
    etl.load()