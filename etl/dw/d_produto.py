import sys
import pandas as pd
import duckdb
from pathlib import Path

raiz_projeto = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(raiz_projeto))

from src.connection.db_connections import DatabaseConnections

class ETLDimensaoProduto:
    def __init__(self):
        
        self.db_stage = DatabaseConnections.get_mongo_stage()
        self.pg_engine = DatabaseConnections.get_pg_dw()
        
        self.df_chapa = None
        self.df_bloco = None
        self.df_material = None
        self.df_classificacao = None
        self.df_origem = None
        self.df_dimensao_final = None

    def extract(self):
        print("1. Extraindo dados do MongoDB (Staging)...")
        self.df_chapa = pd.DataFrame(list(self.db_stage["stg_erp_chapa"].find({}, {"_id": 0})))
        self.df_bloco = pd.DataFrame(list(self.db_stage["stg_erp_bloco"].find({}, {"_id": 0})))
        self.df_material = pd.DataFrame(list(self.db_stage["stg_erp_nome_material"].find({}, {"_id": 0})))
        self.df_classificacao = pd.DataFrame(list(self.db_stage["stg_erp_classificacao_material"].find({}, {"_id": 0})))
        self.df_origem = pd.DataFrame(list(self.db_stage["stg_erp_origem_material"].find({}, {"_id": 0})))
        print(f"   -> Extraídos: {len(self.df_chapa)} chapas.")

    def transform(self):
        print("2. Cruzando tabelas em memória com DuckDB...")
        
        df_chapa = self.df_chapa
        df_bloco = self.df_bloco
        df_material = self.df_material
        df_classificacao = self.df_classificacao
        df_origem = self.df_origem
        
        caminho_sql = Path(__file__).parent / "sql" / "transform_d_produto.sql"
        query = caminho_sql.read_text(encoding="utf-8")
        
        self.df_dimensao_final = duckdb.query(query).to_df()
        
        colunas_texto = ['no_material', 'no_classificacao', 'no_origem']
        for col in colunas_texto:
            if col in self.df_dimensao_final.columns:
                self.df_dimensao_final[col] = self.df_dimensao_final[col].astype(str).str.upper().str.strip()

    def load(self):
        """3. Carga: Envia a dimensão consolidada para o PostgreSQL"""
        print("3. Carregando dados na tabela 'd_produto' do Data Warehouse...")
        
        try:
            self.df_dimensao_final.to_sql(
                name='d_produto',
                schema='public',
                con=self.pg_engine,
                if_exists='append',
                index=False
            )
            print(f"✅ Sucesso! {len(self.df_dimensao_final)} produtos inseridos no PostgreSQL.")
            
        except Exception as e:
            print(f"❌ Erro ao carregar no DW: {e}")

if __name__ == "__main__":
    etl = ETLDimensaoProduto()
    etl.extract()
    etl.transform()
    etl.load()