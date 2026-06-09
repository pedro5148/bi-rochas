import datetime
from decimal import Decimal
from psycopg2.extras import RealDictCursor

from src.connection.db_connections import DBConnections

class ExtratorERP:
    def __init__(self):
        pass

    def sanitizar_registro(self, registro):
        """
        Varre as colunas do registro e converte os tipos do Postgres 
        que o MongoDB (BSON) não aceita nativamente.
        """
        for chave, valor in registro.items():
            # Se for Data sem Hora, converte para Data e Hora (00:00:00)
            if isinstance(valor, datetime.date) and not isinstance(valor, datetime.datetime):
                registro[chave] = datetime.datetime.combine(valor, datetime.datetime.min.time())
            # Se for APENAS Hora
            elif isinstance(valor, datetime.time):
                registro[chave] = str(valor)
            # Se for Decimal, converte para Float
            elif isinstance(valor, Decimal):
                registro[chave] = float(valor)
            elif isinstance(valor, (memoryview, bytes)):
                registro[chave] = None
                
        return registro

    def extrair_e_carregar(self):
        conexao_pg = None
        db_stage = None

        try:
            print("1. Conectando aos bancos de dados através da camada central...")
            
            engine_erp = DBConnections.get_pg_erp()
            conexao_pg = engine_erp.raw_connection()
            conexao_pg.set_client_encoding('latin1')
            cursor_pg = conexao_pg.cursor(cursor_factory=RealDictCursor)
            
            db_stage = DBConnections.get_mongo_stage()

            tabelas_alvo = [
                "cliente",
                "produto",
                "nota_fiscal_saida",
                "nota_produto",
                "movimento_financeiro"
            ]

            print("2. Iniciando extração e carga...")
            for tabela in tabelas_alvo:
                nome_colecao_mongo = f"stg_erp_{tabela}"
                
                db_stage[nome_colecao_mongo].drop()
                
                print(f"   -> Lendo a tabela '{tabela}' do ERP...")
                cursor_pg.execute(f"SELECT * FROM {tabela};")
                registros = cursor_pg.fetchall()

                if registros:
                    registros_sanitizados = [self.sanitizar_registro(dict(r)) for r in registros]
                    
                    print(f"   -> Inserindo {len(registros_sanitizados)} registros no MongoDB ({nome_colecao_mongo})...")
                    db_stage[nome_colecao_mongo].insert_many(registros_sanitizados)
                else:
                    print(f"   -> A tabela '{tabela}' está vazia.")

            print("\n✅ Extração concluída com sucesso! Dados disponíveis na Staging Area.")

        except Exception as e:
            print(f"❌ Erro durante o processo: {e}")

        finally:
            if conexao_pg:
                cursor_pg.close()
                conexao_pg.close()
            if db_stage is not None:
                db_stage.client.close()

if __name__ == "__main__":
    extrator = ExtratorERP()
    extrator.extrair_e_carregar()