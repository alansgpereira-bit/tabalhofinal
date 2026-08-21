import pandas as pd
import numpy as np
import os

def process_telecom_data():
    print("Iniciando o processamento dos dados de Telecom...")
    
    # Caminhos dos arquivos
    base_dir = r"c:\Users\alans\OneDrive\Documents\trabalhofinal"
    dim_path = os.path.join(base_dir, "Dim_projeto.xlsx")
    zam_path = os.path.join(base_dir, "ZAM TOTAL_Line.xlsx")
    output_path = os.path.join(base_dir, "Dim_projeto.xlsx")
    
    if not os.path.exists(dim_path) or not os.path.exists(zam_path):
        print("Erro: Arquivos Excel de origem não encontrados!")
        return

    # 1. Carregar as bases
    print("Carregando Dim_projeto.xlsx...")
    df_dim = pd.read_excel(dim_path)
    
    print("Carregando ZAM TOTAL_Line.xlsx (pode levar alguns segundos devido ao tamanho)...")
    # Carregar apenas as colunas necessárias da tabela fato para economizar memória e tempo
    cols_to_use = [
        'ID Conciliação', 'Status Linha BOQ', 'Valor PO Disposto', 
        'Valor Total BOQ', 'Sld Fornecer/Faturar'
    ]
    df_zam = pd.read_excel(zam_path, usecols=cols_to_use)
    
    # 2. Padronizar as chaves de junção para string
    print("Padronizando chaves de junção...")
    # Dim_projeto 'OC'
    df_dim['OC_str'] = df_dim['OC'].dropna().astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    
    # ZAM 'ID Conciliação'
    df_zam['ID_Conc_str'] = df_zam['ID Conciliação'].dropna().astype(str).str.strip().str.replace(r'\.0$', '', regex=True)
    
    # 3. Agrupar os dados da tabela fato (ZAM) por 'ID Conciliação'
    print("Agrupando dados da base ZAM...")
    
    # Dicionário para armazenar os resultados
    consolidados = {}
    
    # Agrupamos a base ZAM por ID Conciliação para fazer o processamento por OC de forma eficiente
    grouped = df_zam.groupby('ID_Conc_str')
    
    for id_conc, group in grouped:
        # Status únicos deste projeto
        statuses = set(group['Status Linha BOQ'].dropna().unique())
        
        # Regras de Negócio:
        # a) Valor TOTAL EMITIDO: Soma de 'Valor PO Disposto' onde Status Linha BOQ é 'PO Emitido'
        linhas_emitidas = group[group['Status Linha BOQ'] == 'PO Emitido']
        total_emitido = linhas_emitidas['Valor PO Disposto'].sum()
        
        # b) VALOR PENDENTE: 
        # - Para linhas 'PO Emitido': Saldo pendente de faturamento (Sld Fornecer/Faturar)
        # - Para linhas que não são 'PO Emitido' (ex: Criado, Aprovado, Aguardando PO): Todo o valor é pendente (Valor Total BOQ)
        linhas_nao_emitidas = group[group['Status Linha BOQ'] != 'PO Emitido']
        
        pendente_emitido = linhas_emitidas['Sld Fornecer/Faturar'].fillna(0).sum()
        pendente_nao_emitido = linhas_nao_emitidas['Valor Total BOQ'].fillna(0).sum()
        
        total_pendente = pendente_emitido + pendente_nao_emitido
        
        # c) STATUS PO:
        # - Se todas as linhas forem 'PO Emitido' -> 'Emitido'
        # - Se tiver um misto de 'PO Emitido' e outros status -> 'Parcialmente Emitido'
        # - Se não tiver 'PO Emitido' mas tiver 'Criado', 'Aprovado', 'Aguardando PO', 'Aprovação em Andamento', 'Revisado' -> 'Pendente de Emissão'
        # - Se tiver apenas 'Reprovado' -> 'Reprovado'
        if len(statuses) == 0:
            status_po = 'Sem Lançamento'
        elif statuses == {'PO Emitido'}:
            status_po = 'Emitido'
        elif 'PO Emitido' in statuses:
            status_po = 'Parcialmente Emitido'
        elif statuses.intersection({'Criado', 'Aprovado', 'Aguardando PO', 'Aprovação em Andamento', 'Revisado'}):
            status_po = 'Pendente de Emissão'
        elif statuses == {'Reprovado'}:
            status_po = 'Reprovado'
        else:
            status_po = 'Em Análise'
            
        consolidados[id_conc] = {
            'Valor TOTAL EMITIDO': total_emitido,
            'VALOR PENDENTE': total_pendente,
            'STATUS PO': status_po
        }
        
    # 4. Mapear os resultados de volta para a tabela Dim_projeto
    print("Mapeando os resultados consolidados para Dim_projeto...")
    
    def get_metric(oc_str, metric):
        if oc_str in consolidados:
            return consolidados[oc_str][metric]
        else:
            # Caso a OC não exista na base ZAM
            if metric == 'STATUS PO':
                return 'Sem Lançamento'
            return 0.0

    df_dim['Valor TOTAL EMITIDO'] = df_dim['OC_str'].apply(lambda x: get_metric(x, 'Valor TOTAL EMITIDO'))
    df_dim['VALOR PENDENTE'] = df_dim['OC_str'].apply(lambda x: get_metric(x, 'VALOR PENDENTE'))
    df_dim['STATUS PO'] = df_dim['OC_str'].apply(lambda x: get_metric(x, 'STATUS PO'))
    
    # Remover coluna temporária de junção
    df_dim = df_dim.drop(columns=['OC_str'])
    
    # 5. Salvar o arquivo atualizado
    print(f"Salvando o arquivo atualizado em {output_path}...")
    df_dim.to_excel(output_path, index=False)
    print("Processamento de Telecom concluído com sucesso!")

if __name__ == "__main__":
    process_telecom_data()
