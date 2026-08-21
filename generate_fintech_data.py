import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

def generate_data():
    print("Iniciando a geração de dados sintéticos para a Fintech...")
    
    # 1. Configurações e cadastros básicos
    lojas_cidades = [
        # (Loja, Estado, Cidade)
        ("Loja Centro SP", "SP", "São Paulo"),
        ("Loja Paulista SP", "SP", "São Paulo"),
        ("Loja Campinas", "SP", "Campinas"),
        ("Loja Copacabana RJ", "RJ", "Rio de Janeiro"),
        ("Loja Barra RJ", "RJ", "Rio de Janeiro"),
        ("Loja Niterói", "RJ", "Niterói"),
        ("Loja Savassi BH", "MG", "Belo Horizonte"),
        ("Loja Uberlândia", "MG", "Uberlândia"),
        ("Loja Centro Curitiba", "PR", "Curitiba"),
        ("Loja Centro Porto Alegre", "RS", "Porto Alegre"),
        ("Loja Centro Vitória", "ES", "Vitória"),
        ("Loja Centro Florianópolis", "SC", "Florianópolis"),
    ]
    
    produtos = ["TOTENS", "SMART", "CONSIGNADO", "PIX", "PAY"]
    
    # Taxas de comissão fictícias por produto
    taxas_comissao = {
        "TOTENS": 0.05,       # 5%
        "SMART": 0.04,        # 4%
        "CONSIGNADO": 0.02,   # 2%
        "PIX": 0.005,         # 0.5%
        "PAY": 0.015          # 1.5%
    }
    
    bandeiras = ["Visa", "Mastercard", "Elo", "Amex"]
    tipos_pagamento = ["Crédito", "Débito", "Parcelado"]
    
    equipamentos_por_produto = {
        "TOTENS": ["Totem Kiosk K10", "Totem Slim K2"],
        "SMART": ["Smart POS S500", "Smart POS Mini S10"],
        "CONSIGNADO": ["Term. Broker B1"],
        "PIX": ["Web API Pix", "QR Code Fixo"],
        "PAY": ["Web API Pay", "Link de Pagamento"]
    }
    
    # 2. Gerar Tabela de Metas Mensais por Loja (Jan/2025 a Ago/2026)
    meses_anos = []
    start_date = datetime(2025, 1, 1)
    end_date = datetime(2026, 8, 31)
    
    curr = start_date
    while curr <= end_date:
        meses_anos.append((curr.year, curr.month))
        # Ir para o próximo mês
        if curr.month == 12:
            curr = datetime(curr.year + 1, 1, 1)
        else:
            curr = datetime(curr.year, curr.month + 1, 1)
            
    metas_rows = []
    for loja, _, _ in lojas_cidades:
        for ano, mes in meses_anos:
            # Meta de quantidade de vendas por mês (entre 80 e 200 vendas)
            meta_qtd = random.randint(80, 200)
            # Meta de faturamento correspondente (fictício, ex: 100k a 300k)
            meta_fat = meta_qtd * random.randint(1000, 2000)
            metas_rows.append({
                "Loja": loja,
                "Ano": ano,
                "Mês": mes,
                "Meta Quantidade Vendas": meta_qtd,
                "Meta Faturamento": meta_fat
            })
            
    df_metas = pd.DataFrame(metas_rows)
    
    # 3. Gerar Tabela de Transações de Vendas (Jan/2025 a Ago/2026)
    print("Gerando transações de vendas...")
    vendas_rows = []
    
    # Seed para reprodutibilidade
    random.seed(42)
    np.random.seed(42)
    
    # Vamos gerar em média 120 vendas por loja por mês
    total_meses = len(meses_anos)
    total_lojas = len(lojas_cidades)
    
    # Período de dias total
    delta_dias = (end_date - start_date).days + 1
    
    # Para cada dia, geramos algumas vendas distribuídas pelas lojas
    for dia_offset in range(delta_dias):
        data_atual = start_date + timedelta(days=dia_offset)
        ano = data_atual.year
        mes = data_atual.month
        dia_semana = data_atual.strftime("%A") # Nome do dia
        
        # Fator de fim de semana (menos vendas nos domingos, mais nas sextas/sábados)
        fator_dia = 1.2 if data_atual.weekday() in [4, 5] else (0.5 if data_atual.weekday() == 6 else 1.0)
        
        # Gerar vendas para o dia
        num_vendas_dia = int(random.randint(15, 35) * fator_dia)
        
        for _ in range(num_vendas_dia):
            loja, estado, cidade = random.choice(lojas_cidades)
            prod = random.choice(produtos)
            equip = random.choice(equipamentos_por_produto[prod])
            
            # Valor da venda dependendo do produto
            if prod == "TOTENS":
                valor = round(random.uniform(2500.0, 6000.0), 2)
            elif prod == "SMART":
                valor = round(random.uniform(400.0, 1500.0), 2)
            elif prod == "CONSIGNADO":
                valor = round(random.uniform(5000.0, 30000.0), 2)
            elif prod == "PIX":
                valor = round(random.uniform(50.0, 800.0), 2)
            else: # PAY
                valor = round(random.uniform(100.0, 2000.0), 2)
                
            # Comissão
            comissao = round(valor * taxas_comissao[prod], 2)
            
            # Detalhes de pagamento
            if prod in ["TOTENS", "SMART", "PAY"]:
                tipo_pgto = random.choice(tipos_pagamento)
                band = random.choice(bandeiras)
                if tipo_pgto == "Parcelado":
                    parcelas = random.randint(2, 12)
                else:
                    parcelas = 1
            elif prod == "PIX":
                tipo_pgto = "Pix"
                band = "Não se aplica"
                parcelas = 1
            else: # CONSIGNADO
                tipo_pgto = "Consignado"
                band = "Não se aplica"
                parcelas = 1
                
            # Hora da venda (foco no horário comercial 8h-22h)
            hora = random.randint(8, 21)
            minuto = random.randint(0, 59)
            segundo = random.randint(0, 59)
            timestamp_hora = f"{hora:02d}:{minuto:02d}:{segundo:02d}"
            
            vendas_rows.append({
                "ID Venda": f"V{len(vendas_rows)+1:06d}",
                "Data": data_atual.strftime("%Y-%m-%d"),
                "Hora": timestamp_hora,
                "Hora Cheia": hora,
                "Ano": ano,
                "Mês": mes,
                "Dia da Semana": dia_semana,
                "Loja": loja,
                "Estado": estado,
                "Cidade": cidade,
                "Produto": prod,
                "Equipamento": equip,
                "Valor Faturamento": valor,
                "Valor Comissão": comissao,
                "Quantidade": 1,
                "Tipo Pagamento": tipo_pgto,
                "Bandeira": band,
                "Parcelas": parcelas
            })
            
    df_vendas = pd.DataFrame(vendas_rows)
    
    # 4. Salvar em planilhas Excel no workspace do usuário
    base_dir = r"c:\Users\alans\OneDrive\Documents\trabalhofinal"
    vendas_path = os.path.join(base_dir, "vendas_fintech.xlsx")
    metas_path = os.path.join(base_dir, "metas_fintech.xlsx")
    
    print(f"Salvando {vendas_path} (contém {df_vendas.shape[0]} registros)...")
    df_vendas.to_excel(vendas_path, index=False)
    
    print(f"Salvando {metas_path} (contém {df_metas.shape[0]} registros)...")
    df_metas.to_excel(metas_path, index=False)
    
    print("Geração de dados Fintech concluída com sucesso!")

if __name__ == "__main__":
    generate_data()
