WITH financeiro_agg AS (
    SELECT 
        mov_iduni_nsa,
        SUM(CASE WHEN mov_st = 'Q' THEN mov_vrpgt ELSE 0 END) AS vl_recebido_nota,
        SUM(CASE WHEN mov_st = 'P' THEN mov_vr ELSE 0 END) AS vl_pendente_nota
    FROM df_financeiro
    WHERE mov_tp = 'C'
      AND mov_iduni_nsa IS NOT NULL
    GROUP BY mov_iduni_nsa
),

nota_com_financeiro AS (
    SELECT 
        nfs.nsa_iduni,
        nfs.nsa_nr AS numero_nota,
        nfs.nsa_dtemi AS data_emissao,
        nfs.nsa_iduni_cli AS id_cliente_erp,
        COALESCE(NULLIF(nfs.nsa_vr, 0), 1) AS vl_total_nota,
        COALESCE(fin.vl_recebido_nota, 0) AS vl_recebido_nota,
        COALESCE(fin.vl_pendente_nota, 0) AS vl_pendente_nota
    FROM df_nota_fiscal nfs
    LEFT JOIN financeiro_agg fin ON nfs.nsa_iduni = fin.mov_iduni_nsa
)

SELECT 
    COALESCE(dim_cal.sk_data, -1) AS sk_data,
    COALESCE(dim_cli.sk_cliente, -1) AS sk_cliente,
    COALESCE(dim_pro.sk_produto, -1) AS sk_produto,
    
    nf.numero_nota,
    item.npr_iduni::VARCHAR AS cd_item_erp,
    
    item.npr_qt AS qt_vendida,
    item.npr_vr AS vl_faturamento,
    
    ROUND((item.npr_vr / nf.vl_total_nota) * nf.vl_recebido_nota, 2) AS vl_recebido_rateado,
    ROUND((item.npr_vr / nf.vl_total_nota) * nf.vl_pendente_nota, 2) AS vl_pendente_rateado

FROM df_nota_produto item
INNER JOIN nota_com_financeiro nf ON item.npr_iduni_nsa = nf.nsa_iduni
LEFT JOIN dim_cliente dim_cli ON nf.id_cliente_erp::VARCHAR = dim_cli.cd_cliente_erp
LEFT JOIN dim_produto dim_pro ON item.npr_iduni_prd::VARCHAR = dim_pro.cd_chapa_erp
LEFT JOIN dim_calendario dim_cal ON CAST(STRFTIME('%Y%m%d', nf.data_emissao) AS INTEGER) = dim_cal.sk_data