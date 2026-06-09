# Projeto de ETL - Rochas (Data Warehouse)

Este é um pequeno projeto de uma pipeline de Engenharia de Dados (ETL) que extrai dados de um sistema ERP de uma Pedreira, armazena em uma área de Staging e, em seguida, carrega as informações transformadas em um Data Warehouse (DW) focado no faturamento.
Apenas para estudos.

## 🏗️ Arquitetura do Projeto

O fluxo de dados segue a seguinte estrutura:
1. **ERP (PostgreSQL)**
2. **Staging (MongoDB)**
3. **Data Warehouse (PostgreSQL)**
4. **Apache Airflow**

## 🚀 Tecnologias Utilizadas

- **Python 3**
- **Apache Airflow**
- **PostgreSQL** (ERP e DW)
- **MongoDB** (Staging Area)