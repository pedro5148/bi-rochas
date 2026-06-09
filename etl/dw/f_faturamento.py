import sys
import pandas as pd
import duckdb
from pathlib import Path

raiz_projeto = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(raiz_projeto))

from src.connection.db_connections import DatabaseConnections

class ETLFatoFaturamento:
    def __init__(self):
        self.db_stage = DatabaseConnections.get_mongo_stage()
        self.pg_engine = DatabaseConnections.get_pg_dw()
        
        self.df_nota_fiscal = None
        self.df_nota_produto = None
        self.df_financeiro = None
        
        self.dim_cliente = None
        self.dim_produto = None
        self.dim_calendario = None
        
        self.df_fato_final = None

    def extract(self):
        """Puxa os dados transacionais do MongoDB"""
        print("1. Extraindo fatos do MongoDB (Staging)...")
        self.df_nota_fiscal = pd.DataFrame(list(self.db_stage["stg_erp_nota_fiscal_saida"].find({}, {"_id": 0})))
        self.df_nota_produto = pd.DataFrame(list(self.db_stage["stg_erp_nota_produto"].find({}, {"_id": 0})))
        self.df_financeiro = pd.DataFrame(list(self.db_stage["stg_erp_movimento_financeiro"].find({}, {"_id": 0})))
        print(f"   -> Extraídos: {len(self.df_nota_fiscal)} notas, {len(self.df_nota_produto)} itens, {len(self.df_financeiro)} movimentos financeiros.")

    def extract_dimensions(self):
        """Puxa as SKs do DW para fazer o cruzamento em memória"""
        print("2. Carregando chaves das Dimensões do PostgreSQL...")
        self.dim_cliente = pd.read_sql("SELECT sk_cliente, cd_cliente_erp FROM d_cliente", con=self.pg_engine)
        self.dim_produto = pd.read_sql("SELECT sk_produto, cd_chapa_erp FROM d_produto", con=self.pg_engine)
        self.dim_calendario = pd.read_sql("SELECT sk_data FROM d_calendario", con=self.pg_engine)

    def transform(self):
        """Executa o SQL de agregação e rateio"""
        print("3. Cruzando fatos e dimensões em memória com DuckDB...")
        
        df_nota_fiscal = self.df_nota_fiscal
        df_nota_produto = self.df_nota_produto
        df_financeiro = self.df_financeiro
        dim_cliente = self.dim_cliente
        dim_produto = self.dim_produto
        dim_calendario = self.dim_calendario
        
        caminho_sql = Path(__file__).parent / "sql" / "transform_f_faturamento.sql"
        query = caminho_sql.read_text(encoding="utf-8")
        
        self.df_fato_final = duckdb.query(query).to_df()

    def load(self):
        """Envia a Fato para o DW"""
        print("4. Carregando dados na tabela 'f_faturamento' do DW...")
        try:
            self.df_fato_final.to_sql('f_faturamento', schema='public', con=self.pg_engine, if_exists='replace', index=False)
            print(f"✅ Sucesso! {len(self.df_fato_final)} registros inseridos na Tabela Fato.")
        except Exception as e:
            print(f"❌ Erro ao carregar: {e}")

if __name__ == "__main__":
    etl = ETLFatoFaturamento()
    etl.extract()
    etl.extract_dimensions()
    etl.transform()
    etl.load()