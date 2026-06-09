CREATE SCHEMA IF NOT EXISTS dw;

CREATE TABLE dw.d_calendario (
    sk_data INTEGER PRIMARY KEY,
    dt_completa DATE NOT NULL,
    nu_dia INTEGER,
    nu_mes INTEGER,
    nu_ano INTEGER,
    no_mes VARCHAR(20),
    nu_trimestre INTEGER,
    dt_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dw.d_cliente (
    sk_cliente INTEGER PRIMARY KEY,
    cd_cliente_erp VARCHAR(50),
    no_razao_social VARCHAR(200),
    no_cidade VARCHAR(100),
    sg_estado VARCHAR(2),
    no_mercado VARCHAR(50),
    dt_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dw.d_produto (
    sk_produto INTEGER PRIMARY KEY,
    cd_produto_erp VARCHAR(50),
    no_material VARCHAR(100),
    ds_tipo_geologico VARCHAR(50),
    ds_espessura VARCHAR(20),
    ds_acabamento VARCHAR(50),
    dt_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dw.d_vendedor (
    sk_vendedor INTEGER PRIMARY KEY,
    cd_vendedor_erp VARCHAR(50),
    no_vendedor VARCHAR(100),
    no_equipe VARCHAR(50),
    dt_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dw.f_vendas_chapas (
    sk_data INTEGER NOT NULL,
    sk_cliente INTEGER NOT NULL,
    sk_produto INTEGER NOT NULL,
    sk_vendedor INTEGER NOT NULL,
    cd_nota_fiscal VARCHAR(50),
    vl_faturamento NUMERIC(15,2),
    qt_m2_vendido NUMERIC(10,3),
    qt_chapas INTEGER,
    dt_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT fk_tempo FOREIGN KEY (sk_data) REFERENCES dw.d_calendario (sk_data),
    CONSTRAINT fk_cliente FOREIGN KEY (sk_cliente) REFERENCES dw.d_cliente (sk_cliente),
    CONSTRAINT fk_produto FOREIGN KEY (sk_produto) REFERENCES dw.d_produto (sk_produto),
    CONSTRAINT fk_vendedor FOREIGN KEY (sk_vendedor) REFERENCES dw.d_vendedor (sk_vendedor)
);