# Guia de Implementação no Power BI: Cockpit Gerencial Fintech

Este guia fornece o passo a passo completo para importar os dados gerados, estruturar o modelo dimensional e criar os visuais transparentes e dinâmicos no Power BI de acordo com as regras de negócio especificadas em `Dashboard_Cliente.docx`.

---

## 1. Conexão e Importação de Dados

1. Abra o **Power BI Desktop**.
2. Clique em **Obter Dados** > **Pasta de Trabalho do Excel**.
3. Selecione e importe os dois arquivos gerados no seu diretório:
   - `vendas_fintech.xlsx` (Carregue a tabela/sheet contendo as transações).
   - `metas_fintech.xlsx` (Carregue a tabela/sheet contendo as metas por loja).
4. No menu de importação, clique em **Transformar Dados** para abrir o **Power Query Editor**.
5. Verifique se os tipos de dados foram detectados corretamente:
   - `Data` como tipo **Data**.
   - `Valor Faturamento` e `Valor Comissão` como **Número Decimal Fixo** ou **Decimal**.
   - `Hora` como **Texto** (para formatação) ou `Hora Cheia` como **Número Inteiro**.
   - `Loja`, `Estado`, `Cidade`, `Produto`, `Equipamento`, `Tipo Pagamento`, `Bandeira` como **Texto**.
6. Clique em **Fechar e Aplicar**.

---

## 2. Modelagem Dimensional (Star Schema)

Para garantir alta performance e filtros consistentes, crie um modelo em estrela (Star Schema):

1. **Criar a Tabela Calendário (dCalendario) via DAX**:
   Vá em **Exibição de Tabela** > **Nova Tabela** e insira a fórmula:
   ```dax
   dCalendario = 
   ADDCOLUMNS(
       CALENDAR(MIN(vendas_fintech[Data]), MAX(vendas_fintech[Data])),
       "Ano", YEAR([Date]),
       "Mês Num", MONTH([Date]),
       "Nome Mês", FORMAT([Date], "MMMM"),
       "Mês Ano Num", YEAR([Date]) * 100 + MONTH([Date]),
       "Mês Ano", FORMAT([Date], "mmm/yyyy"),
       "Dia da Semana Num", WEEKDAY([Date]),
       "Dia da Semana", FORMAT([Date], "dddd")
   )
   ```
   *Dica: Ordene a coluna `Mês Ano` pela coluna `Mês Ano Num`, e a coluna `Nome Mês` por `Mês Num`.*

2. **Criar Relacionamentos (Exibição de Modelo)**:
   - Conecte `dCalendario[Date]` a `vendas_fintech[Data]` (Relação de 1 para Muitos `1:*`).
   - Conecte `metas_fintech[Loja]` a `vendas_fintech[Loja]` (Para criar um elo de filtragem indireto, ou idealmente crie uma tabela de dimensão de lojas `dLoja` única contendo Loja, Estado, Cidade e ligue-a a ambas as tabelas de fatos).
   - Para criar a dimensão de lojas (`dLoja`):
     ```dax
     dLoja = SUMMARIZE(vendas_fintech, vendas_fintech[Loja], vendas_fintech[Estado], vendas_fintech[Cidade])
     ```
     Ligue `dLoja[Loja]` para `vendas_fintech[Loja]` (`1:*`) e `dLoja[Loja]` para `metas_fintech[Loja]` (`1:*`).

---

## 3. Criação das Medidas DAX

Crie uma tabela dedicada a medidas (ou adicione-as na fato) com as seguintes fórmulas obrigatórias:

### Medidas Principais
*   **Faturamento Total**:
    ```dax
    Faturamento Total = SUM(vendas_fintech[Valor Faturamento])
    ```
*   **Comissão Total**:
    ```dax
    Comissao Total = SUM(vendas_fintech[Valor Comissão])
    ```
*   **Quantidade de Vendas**:
    ```dax
    Quantidade Vendas = SUM(vendas_fintech[Quantidade])
    ```
*   **Ticket Médio**:
    ```dax
    Ticket Medio = DIVIDE([Faturamento Total], [Quantidade Vendas], 0)
    ```

### Atingimento de Metas
*   **Meta de Quantidade Mensal**:
    ```dax
    Meta Qtd Mensal = SUM(metas_fintech[Meta Quantidade Vendas])
    ```
*   **Atingimento da Meta (%)**:
    ```dax
    Atingimento Meta % = DIVIDE([Quantidade Vendas], [Meta Qtd Mensal], 0)
    ```

### Métricas Avançadas
*   **Faturamento Acumulado (Histórico desde a Inauguração)**:
    ```dax
    Faturamento Acumulado = 
    CALCULATE(
        [Faturamento Total],
        FILTER(
            ALLSELECTED(dCalendario),
            dCalendario[Date] <= MAX(dCalendario[Date])
        )
    )
    ```
*   **Ranking de Lojas (TOP N)**:
    ```dax
    Rank Lojas = RANKX(ALL(dLoja), [Faturamento Total])
    ```

---

## 4. Configurações de Design e Canvas (1850 x 1300)

De acordo com a especificação do cliente:

1. **Configuração da Tela**:
   - Selecione a página do relatório (clique fora de qualquer visual).
   - No painel de **Formatação** > **Configurações de Tela**:
     - **Tipo**: Personalizado.
     - **Largura**: `1850 px`.
     - **Altura**: `1300 px`.
2. **Plano de Fundo Personalizado**:
   - Desenhe um fundo degradê escuro (azul escuro para roxo escuro) usando o PowerPoint (salve como PNG) ou defina nas configurações de tela:
     - **Tela de Fundo**: Cor `#0F172A` com transparência em `0%`.
3. **Estilo Transparente (Glassmorphism)**:
   - Para todos os cartões e gráficos do relatório:
     - Acesse **Formatação do Visual** > **Geral** > **Efeitos**.
     - Ative **Tela de Fundo** e defina uma cor escura (ex: `#1E293B` ou a cor do tema) e ajuste a **Transparência para 60% a 70%**.
     - Ative a **Borda Visual**, defina a cor como `#FFFFFF` com **Transparência em 90%** (borda quase invisível) e configure os cantos arredondados para `12 px`.
     - Ative **Sombra** com cor preta, opacidade de `30%` e tamanho reduzido.

---

## 5. Estruturação das Páginas e Visuais

### Página 1: Cockpit Principal
*   **Segmentadores Laterais (Painel de Filtros)**:
    - Estado (UF), Cidade, Loja Específica, Ano e Mês (usando listas suspensas limpas).
*   **Barra de Pesquisa**:
    - Adicione o visual padrão de **Pesquisa** ou use o segmentador de Loja configurado no modo "Pesquisa" (clique nos três pontinhos do visual de segmentação e ative "Pesquisa").
*   **Cards de Indicadores (KPIs)**:
    - Crie 5 cartões (ou use o novo visual de Cartão de Linha do Power BI) alinhados no topo para: Faturamento Total, Comissão Total, Quantidade de Vendas, Ticket Médio e Atingimento da Meta (com barra de progresso ou cores condicionais).
*   **Visual de Evolução (Vendas x Meta)**:
    - **Gráfico de colunas clusterizadas e de linhas**.
    - Eixo X: `dCalendario[Mês Ano]`.
    - Eixo Y de Colunas: `[Quantidade Vendas]`.
    - Eixo Y de Linhas: `[Meta Qtd Mensal]`.
*   **Visual Top Lojas**:
    - **Gráfico de barras horizontais**.
    - Eixo Y: `dLoja[Loja]`.
    - Eixo X: `[Faturamento Total]`.
    - Filtro no visual: Filtrar as 10 melhores lojas (Filtro Top N).
*   **Visual Distribuição por Produto**:
    - **Gráfico de Rosca**.
    - Legenda: `vendas_fintech[Produto]`.
    - Valores: `[Faturamento Total]`.

### Página 2: Volume e Detalhes
*   **Volume por Horário**:
    - **Gráfico de área** ou linha.
    - Eixo X: `vendas_fintech[Hora Cheia]` ou `vendas_fintech[Hora]`.
    - Valores: `[Quantidade Vendas]`.
*   **Volume por Dia da Semana**:
    - **Gráfico de colunas**.
    - Eixo X: `dCalendario[Dia da Semana]`.
    - Valores: `[Quantidade Vendas]`.
*   **Detalhes de Cartões (Bandeiras e Parcelas)**:
    - Um **Gráfico de Rosca** para `vendas_fintech[Bandeira]` filtrando transações em cartão.
    - Um **Gráfico de Colunas** para as parcelas (`vendas_fintech[Parcelas]`) mostrando a quantidade.

### Página 3: Comparativo de Lojas
*   **Segmentador de Comparação**:
    - Crie um segmentador de lojas que permita múltipla seleção (Segure Ctrl ou configure para permitir seleção múltipla).
*   **Gráficos Lado a Lado**:
    - Três gráficos de colunas para comparar o Faturamento, Comissão e Quantidade de Vendas entre as lojas selecionadas.

---

## 6. Funcionalidades Avançadas (Drill-through e Links)

Para implementar a regra: *"No gráfico que mostrar o TOP 10 das lojas deverá ter link para outra aba e neste apresentar as demais informações."*

1. Crie uma página de detalhamento chamada **"Detalhamento Loja"**.
2. Na página "Detalhamento Loja", adicione o campo `dLoja[Loja]` na área de **Filtros de Drill-through (Obturação de Dados)** do Power BI.
3. Agora, quando o usuário estiver no Cockpit Geral (Página 1), ele poderá clicar com o **botão direito** em qualquer barra do gráfico "Top 10 Lojas", selecionar **Drill-through (Obter Detalhes)** > **Detalhamento Loja** para ser redirecionado para a tela com todos os números, comissões, vendas e parcelamentos específicos daquela loja.
