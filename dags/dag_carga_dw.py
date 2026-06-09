from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'pedro',
    'depends_on_past': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='carga_diaria_rochas_dw',
    default_args=default_args,
    description='Pipeline completo de ETL: ERP Pedreira -> Staging -> DW',
    schedule_interval='0 2 * * *',
    start_date=datetime(2026, 6, 1),
    catchup=False,
    tags=['faturamento', 'dw', 'producao'],
) as dag:

    task_extracao = BashOperator(
        task_id='1_extracao_mongodb_staging',
        bash_command='export PYTHONPATH=/opt/airflow && cd /opt/airflow && python etl/stage/erp/extract_erp.py'
    )

    task_dim_cliente = BashOperator(
        task_id='2a_carga_dim_cliente',
        bash_command='export PYTHONPATH=/opt/airflow && cd /opt/airflow && python etl/dw/d_cliente.py'
    )

    task_dim_produto = BashOperator(
        task_id='2b_carga_dim_produto',
        bash_command='export PYTHONPATH=/opt/airflow && cd /opt/airflow && python etl/dw/d_produto.py'
    )

    task_fato_faturamento = BashOperator(
        task_id='3_carga_fato_faturamento',
        bash_command='export PYTHONPATH=/opt/airflow && cd /opt/airflow && python etl/dw/f_faturamento.py'
    )

    task_extracao >> [task_dim_cliente, task_dim_produto] >> task_fato_faturamento