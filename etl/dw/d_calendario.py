import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv, find_dotenv

caminho_env = "/home/${USER}/Projetos/rochas/docs/docker/.env"
load_dotenv(caminho_env)

class ETLDimensaoCalendario:
    def __init__(self):
        
        self.pg_engine = create_engine(f"postgresql+psycopg2://{os.getenv('USER_DW')}:{os.getenv('PWD_DW')}@localhost:{os.getenv('PORT_DW')}/rochas_dw")
        self.df_calendario = None

    def gerar_calendario(self, data_inicio='2000-01-01', data_fim='2030-12-31'):
        """Gera a dimensão tempo matematicamente em memória"""
        print(f"1. Gerando calendário de {data_inicio} até {data_fim}...")

        datas = pd.date_range(start=data_inicio, end=data_fim, freq='D')
        df = pd.DataFrame({'dt_data': datas})

        meses_pt = {1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril', 5: 'Maio', 6: 'Junho', 
                    7: 'Julho', 8: 'Agosto', 9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'}
        
        dias_pt = {0: 'Segunda-feira', 1: 'Terça-feira', 2: 'Quarta-feira', 
                   3: 'Quinta-feira', 4: 'Sexta-feira', 5: 'Sábado', 6: 'Domingo'}

        print("2. Calculando atributos temporais (SK, Ano, Mês, Trimestre)...")
        
        df['sk_data'] = df['dt_data'].dt.strftime('%Y%m%d').astype(int)
        
        df['nr_ano'] = df['dt_data'].dt.year
        df['nr_mes'] = df['dt_data'].dt.month
        df['nm_mes'] = df['nr_mes'].map(meses_pt)
        
        df['nr_dia'] = df['dt_data'].dt.day
        df['nr_dia_semana'] = df['dt_data'].dt.weekday + 1 # +1 para Segunda = 1, Domingo = 7
        df['nm_dia_semana'] = df['dt_data'].dt.weekday.map(dias_pt)
        
        df['nr_trimestre'] = df['dt_data'].dt.quarter
        
        df['fl_final_semana'] = df['dt_data'].dt.weekday.isin([5, 6])

        self.df_calendario = df[['sk_data', 'dt_data', 'nr_ano', 'nr_mes', 'nm_mes', 
                                 'nr_dia', 'nr_dia_semana', 'nm_dia_semana', 'nr_trimestre', 'fl_final_semana']]
        
        print(f"   -> Calendário gerado com {len(self.df_calendario)} dias.")

    def load(self):
        """Carga: Envia o calendário gerado para o PostgreSQL"""
        print("3. Carregando dados na tabela 'd_calendario' do Data Warehouse...")
        
        try:
            self.df_calendario.to_sql(
                name='d_calendario',
                schema='public',
                con=self.pg_engine,
                if_exists='append',
                index=False
            )
            print(f"✅ Sucesso! Tabela d_calendario populada no PostgreSQL.")
            
        except Exception as e:
            print(f"❌ Erro ao carregar no DW: {e}")

if __name__ == "__main__":
    etl = ETLDimensaoCalendario()
    etl.gerar_calendario('2001-01-01', '2030-12-31')
    etl.load()