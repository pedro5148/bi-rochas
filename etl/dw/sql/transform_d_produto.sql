SELECT 
    ROW_NUMBER() OVER() AS sk_produto,
    chp.cha_iduni::VARCHAR AS cd_chapa_erp,
    chp.cha_nr AS nu_chapa,
    CASE
        WHEN chp.cha_cdbloavl <> '' THEN chp.cha_cdbloavl
        ELSE blo.blo_cd
    END AS nu_bloco,
    mat.nma_nm AS no_material,
    cls.cma_dc AS no_classificacao,
    ori.ori_nm AS no_origem,
    CURRENT_TIMESTAMP AS dt_atualizacao
        
FROM df_chapa chp
LEFT JOIN df_bloco blo ON chp.cha_iduni_blo = blo.blo_iduni 
LEFT JOIN df_material mat ON chp.cha_iduni_nma = mat.nma_iduni 
LEFT JOIN df_classificacao cls ON chp.cha_iduni_cma = cls.cma_iduni 
LEFT JOIN df_origem ori ON blo.blo_iduni_ori = ori.ori_iduni