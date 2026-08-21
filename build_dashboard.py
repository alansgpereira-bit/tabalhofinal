import pandas as pd
import json
import os

def build_dashboard():
    print("Iniciando a compilação do dashboard dinâmico em HTML...")
    
    base_dir = r"c:\Users\alans\OneDrive\Documents\trabalhofinal"
    vendas_path = os.path.join(base_dir, "vendas_fintech.xlsx")
    metas_path = os.path.join(base_dir, "metas_fintech.xlsx")
    output_html_path = os.path.join(base_dir, "dashboard_fintech.html")
    
    if not os.path.exists(vendas_path) or not os.path.exists(metas_path):
        print("Erro: Bases de dados da fintech não encontradas. Rode generate_fintech_data.py primeiro.")
        return
        
    df_vendas = pd.read_excel(vendas_path)
    df_metas = pd.read_excel(metas_path)
    
    # Otimizar tamanho do JSON encurtando chaves
    # Chaves: dt (data), hr (hora), h (hora cheia), lj (loja), uf (estado), cid (cidade), pd (produto), eq (equipamento), fat (faturamento), com (comissão), tp (tipo pagamento), bd (bandeira), pc (parcelas)
    vendas_list = []
    for _, r in df_vendas.iterrows():
        vendas_list.append({
            "dt": str(r["Data"])[:10],
            "hr": str(r["Hora"]),
            "h": int(r["Hora Cheia"]),
            "lj": str(r["Loja"]),
            "uf": str(r["Estado"]),
            "cid": str(r["Cidade"]),
            "pd": str(r["Produto"]),
            "eq": str(r["Equipamento"]),
            "fat": float(r["Valor Faturamento"]),
            "com": float(r["Valor Comissão"]),
            "tp": str(r["Tipo Pagamento"]),
            "bd": str(r["Bandeira"]),
            "pc": int(r["Parcelas"])
        })
        
    metas_list = []
    for _, r in df_metas.iterrows():
        metas_list.append({
            "lj": str(r["Loja"]),
            "ano": int(r["Ano"]),
            "mes": int(r["Mês"]),
            "mq": int(r["Meta Quantidade Vendas"]),
            "mf": float(r["Meta Faturamento"])
        })
        
    vendas_json = json.dumps(vendas_list, ensure_ascii=False)
    metas_json = json.dumps(metas_list, ensure_ascii=False)
    
    # HTML Template
    html_content = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Cockpit Gerencial - Fintech Vendas</title>
    <!-- Tailwind CSS para estilização moderna e limpa -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- FontAwesome para ícones elegantes -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <!-- Chart.js para gráficos dinâmicos -->
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        /* Tamanho de tela especificado pelas regras: 1850 x 1300 */
        body {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #f8fafc;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .dashboard-container {
            width: 1850px;
            height: 1300px;
            max-width: 1850px;
            max-height: 1300px;
            margin: 0 auto;
            position: relative;
            overflow: hidden;
            display: flex;
            flex-direction: column;
        }
        /* Glassmorphism para os gráficos estilo transparente */
        .glass-card {
            background: rgba(30, 41, 59, 0.45);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            transition: all 0.3s ease;
        }
        .glass-card:hover {
            border-color: rgba(255, 255, 255, 0.15);
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        }
        .scrollbar-hide::-webkit-scrollbar {
            display: none;
        }
        .scrollbar-hide {
            -ms-overflow-style: none;
            scrollbar-width: none;
        }
    </style>
</head>
<body class="p-4 flex items-center justify-center min-h-screen overflow-auto bg-slate-950">

    <div class="dashboard-container p-6 bg-slate-900 border border-slate-800 rounded-2xl shadow-2xl">
        
        <!-- CABEÇALHO -->
        <header class="flex justify-between items-center mb-6 pb-4 border-b border-slate-800">
            <div>
                <h1 class="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-indigo-500">
                    <i class="fa-solid fa-chart-line mr-2"></i>Cockpit Gerencial - Fintech Vendas
                </h1>
                <p class="text-sm text-slate-400">Consolidado Geral de Negócios (Totens, Smart, Consignado, Pix, Pay) • 1850x1300 px</p>
            </div>
            
            <!-- Barra de Pesquisa Rápida de Loja -->
            <div class="flex items-center gap-4">
                <div class="relative">
                    <input type="text" id="searchLojaInput" placeholder="Pesquisar loja..." 
                           class="w-64 bg-slate-800 border border-slate-700 rounded-lg px-4 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400"
                           onkeyup="filtrarPorPesquisa()">
                    <i class="fa-solid fa-search absolute right-3 top-2.5 text-slate-500"></i>
                </div>
                
                <!-- Abas de Navegação -->
                <nav class="flex bg-slate-800 p-1 rounded-lg border border-slate-700">
                    <button onclick="mudarAba('p1')" id="btn-p1" class="px-4 py-2 text-sm font-semibold rounded-md bg-cyan-500 text-slate-950 transition-all duration-300">
                        <i class="fa-solid fa-house-chimney mr-2"></i>Cockpit Principal
                    </button>
                    <button onclick="mudarAba('p2')" id="btn-p2" class="px-4 py-2 text-sm font-semibold rounded-md text-slate-300 hover:text-slate-100 transition-all duration-300">
                        <i class="fa-solid fa-clock-rotate-left mr-2"></i>Volume & Detalhes
                    </button>
                    <button onclick="mudarAba('p3')" id="btn-p3" class="px-4 py-2 text-sm font-semibold rounded-md text-slate-300 hover:text-slate-100 transition-all duration-300">
                        <i class="fa-solid fa-code-compare mr-2"></i>Comparativo Lojas
                    </button>
                </nav>
            </div>
        </header>

        <!-- LAYOUT PRINCIPAL (FILTROS + CONTEÚDO) -->
        <div class="flex-1 flex gap-6 overflow-hidden">
            
            <!-- SIDEBAR DE FILTROS LATERAIS -->
            <aside class="w-80 glass-card p-5 flex flex-col gap-5 overflow-y-auto">
                <div class="flex items-center justify-between">
                    <h3 class="font-bold text-lg text-slate-200"><i class="fa-solid fa-filter mr-2 text-cyan-400"></i>Filtros Globais</h3>
                    <button onclick="limparFiltros()" class="text-xs text-slate-400 hover:text-cyan-400 transition-all">Limpar Tudo</button>
                </div>
                
                <!-- Seletores -->
                <div class="flex flex-col gap-4 flex-1">
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Estado (UF)</label>
                        <select id="filtroUF" onchange="atualizarCidades(); aplicarFiltros();" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400">
                            <option value="">Todos</option>
                        </select>
                    </div>
                    
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Cidade</label>
                        <select id="filtroCidade" onchange="aplicarFiltros()" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400">
                            <option value="">Todas</option>
                        </select>
                    </div>
                    
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Loja Específica</label>
                        <select id="filtroLoja" onchange="aplicarFiltros()" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400">
                            <option value="">Todas</option>
                        </select>
                    </div>
                    
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Ano</label>
                        <select id="filtroAno" onchange="aplicarFiltros()" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400">
                            <option value="">Todos</option>
                            <option value="2025">2025</option>
                            <option value="2026">2026</option>
                        </select>
                    </div>
                    
                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Mês</label>
                        <select id="filtroMes" onchange="aplicarFiltros()" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400">
                            <option value="">Todos</option>
                            <option value="1">Janeiro</option>
                            <option value="2">Fevereiro</option>
                            <option value="3">Março</option>
                            <option value="4">Abril</option>
                            <option value="5">Maio</option>
                            <option value="6">Junho</option>
                            <option value="7">Julho</option>
                            <option value="8">Agosto</option>
                            <option value="9">Setembro</option>
                            <option value="10">Outubro</option>
                            <option value="11">Novembro</option>
                            <option value="12">Dezembro</option>
                        </select>
                    </div>

                    <div>
                        <label class="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Equipamento</label>
                        <select id="filtroEquipamento" onchange="aplicarFiltros()" class="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-cyan-400">
                            <option value="">Todos</option>
                        </select>
                    </div>
                </div>

                <!-- Footer do Sidebar -->
                <div class="border-t border-slate-800 pt-4 mt-auto text-xs text-slate-500">
                    <p><i class="fa-solid fa-circle text-green-500 mr-2 anim-pulse"></i>Base Consolidada: API Ativa</p>
                    <p id="totalRegistrosFiltro" class="mt-1">Carregando...</p>
                </div>
            </aside>

            <!-- CONTEÚDO PRINCIPAL DAS ABAS -->
            <main class="flex-1 overflow-hidden relative">
                
                <!-- ================= ABA 1: COCKPIT PRINCIPAL ================= -->
                <div id="aba-p1" class="absolute inset-0 flex flex-col gap-6 overflow-y-auto scrollbar-hide pr-2">
                    
                    <!-- KPIS - 5 CARDS GRANDES -->
                    <div class="grid grid-cols-5 gap-4">
                        <div class="glass-card p-4 flex items-center gap-4">
                            <div class="bg-cyan-500/10 p-3 rounded-lg text-cyan-400 text-2xl">
                                <i class="fa-solid fa-brazilian-real-sign"></i>
                            </div>
                            <div>
                                <span class="block text-xs text-slate-400 uppercase font-semibold">Faturamento Total</span>
                                <span id="kpi-faturamento" class="text-xl font-bold text-slate-100">R$ 0,00</span>
                            </div>
                        </div>
                        
                        <div class="glass-card p-4 flex items-center gap-4">
                            <div class="bg-indigo-500/10 p-3 rounded-lg text-indigo-400 text-2xl">
                                <i class="fa-solid fa-handshake-angle"></i>
                            </div>
                            <div>
                                <span class="block text-xs text-slate-400 uppercase font-semibold">Comissão Total</span>
                                <span id="kpi-comissao" class="text-xl font-bold text-slate-100">R$ 0,00</span>
                            </div>
                        </div>

                        <div class="glass-card p-4 flex items-center gap-4">
                            <div class="bg-emerald-500/10 p-3 rounded-lg text-emerald-400 text-2xl">
                                <i class="fa-solid fa-cart-shopping"></i>
                            </div>
                            <div>
                                <span class="block text-xs text-slate-400 uppercase font-semibold">Quantidade Vendas</span>
                                <span id="kpi-quantidade" class="text-xl font-bold text-slate-100">0</span>
                            </div>
                        </div>

                        <div class="glass-card p-4 flex items-center gap-4">
                            <div class="bg-purple-500/10 p-3 rounded-lg text-purple-400 text-2xl">
                                <i class="fa-solid fa-tags"></i>
                            </div>
                            <div>
                                <span class="block text-xs text-slate-400 uppercase font-semibold">Ticket Médio</span>
                                <span id="kpi-ticket" class="text-xl font-bold text-slate-100">R$ 0,00</span>
                            </div>
                        </div>

                        <div class="glass-card p-4 flex items-center gap-4">
                            <div class="bg-amber-500/10 p-3 rounded-lg text-amber-400 text-2xl">
                                <i class="fa-solid fa-bullseye"></i>
                            </div>
                            <div class="flex-1">
                                <span class="block text-xs text-slate-400 uppercase font-semibold">Atingimento da Meta</span>
                                <div class="flex items-center justify-between">
                                    <span id="kpi-meta-perc" class="text-xl font-bold text-slate-100">0%</span>
                                    <span id="kpi-meta-status" class="text-xxs px-1.5 py-0.5 rounded bg-slate-800 text-amber-400 border border-amber-400/20">Abaixo</span>
                                </div>
                                <!-- Progress bar -->
                                <div class="w-full bg-slate-800 h-1.5 rounded-full mt-1.5 overflow-hidden">
                                    <div id="kpi-meta-progress" class="bg-amber-400 h-full rounded-full transition-all duration-500" style="width: 0%"></div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- GRÁFICOS ABA 1 -->
                    <div class="grid grid-cols-3 gap-6 flex-1 min-h-[400px]">
                        
                        <!-- Vendas x Meta Mensal -->
                        <div class="glass-card p-5 flex flex-col col-span-2">
                            <div class="flex justify-between items-center mb-4">
                                <h4 class="font-bold text-slate-200"><i class="fa-solid fa-chart-simple mr-2 text-cyan-400"></i>Evolução de Vendas X Meta Mensal</h4>
                                <span class="text-xs text-slate-500">Histórico de Performance</span>
                            </div>
                            <div class="flex-1 relative">
                                <canvas id="chartVendasMeta"></canvas>
                            </div>
                        </div>
                        
                        <!-- Top 10 Lojas (com Link/Drill-through) -->
                        <div class="glass-card p-5 flex flex-col">
                            <div class="flex justify-between items-center mb-4">
                                <div>
                                    <h4 class="font-bold text-slate-200"><i class="fa-solid fa-trophy mr-2 text-amber-400"></i>Top 10 Lojas</h4>
                                    <span class="text-xxs text-cyan-400 font-semibold cursor-pointer hover:underline" onclick="irParaAbaDetalhesLojas()">
                                        Clique para detalhar todas as lojas <i class="fa-solid fa-arrow-right-long ml-1"></i>
                                    </span>
                                </div>
                            </div>
                            <div class="flex-1 relative">
                                <canvas id="chartTopLojas"></canvas>
                            </div>
                        </div>
                    </div>
                    
                    <!-- SEGUNDA LINHA DE GRÁFICOS ABA 1 -->
                    <div class="grid grid-cols-3 gap-6 h-[320px]">
                        
                        <!-- Ticket Médio por Loja e Produto -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-chart-pie mr-2 text-purple-400"></i>Distribuição por Produto</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartFaturamentoProduto"></canvas>
                            </div>
                        </div>
                        
                        <!-- Raio-X Detalhado por Loja Selecionada -->
                        <div class="glass-card p-5 flex flex-col col-span-2 overflow-hidden">
                            <div class="flex justify-between items-center mb-3">
                                <h4 class="font-bold text-slate-200"><i class="fa-solid fa-circle-info mr-2 text-indigo-400"></i>Raio-X de Resultados da Loja</h4>
                                <span id="raiox-loja-nome" class="font-semibold text-cyan-400 text-sm">Todas as Lojas (Geral)</span>
                            </div>
                            
                            <!-- Grid de Métricas da Loja -->
                            <div class="grid grid-cols-4 gap-4 mb-4">
                                <div class="bg-slate-800/40 border border-slate-700/30 p-2.5 rounded-lg text-center">
                                    <span class="block text-xxs text-slate-400 uppercase">Equipamentos Ativos</span>
                                    <span id="raiox-equipamentos" class="text-base font-bold text-slate-200">-</span>
                                </div>
                                <div class="bg-slate-800/40 border border-slate-700/30 p-2.5 rounded-lg text-center">
                                    <span class="block text-xxs text-slate-400 uppercase">Parcelamentos (Faturado)</span>
                                    <span id="raiox-parcelado" class="text-base font-bold text-emerald-400">-</span>
                                </div>
                                <div class="bg-slate-800/40 border border-slate-700/30 p-2.5 rounded-lg text-center">
                                    <span class="block text-xxs text-slate-400 uppercase">Total Transações</span>
                                    <span id="raiox-transacoes" class="text-base font-bold text-indigo-400">-</span>
                                </div>
                                <div class="bg-slate-800/40 border border-slate-700/30 p-2.5 rounded-lg text-center">
                                    <span class="block text-xxs text-slate-400 uppercase">% da Meta Anual</span>
                                    <span id="raiox-meta-perc" class="text-base font-bold text-amber-400">-</span>
                                </div>
                            </div>
                            
                            <!-- Tabela de Produtos da Loja Selecionada -->
                            <div class="flex-1 overflow-y-auto scrollbar-hide border border-slate-800 rounded-lg">
                                <table class="w-full text-left text-xs border-collapse">
                                    <thead>
                                        <tr class="bg-slate-800 text-slate-400 sticky top-0">
                                            <th class="p-2 border-b border-slate-700">Produto</th>
                                            <th class="p-2 border-b border-slate-700 text-right">Vendas (Qtd)</th>
                                            <th class="p-2 border-b border-slate-700 text-right">Faturamento</th>
                                            <th class="p-2 border-b border-slate-700 text-right">Comissão</th>
                                            <th class="p-2 border-b border-slate-700 text-right">Ticket Médio</th>
                                        </tr>
                                    </thead>
                                    <tbody id="raiox-tabela-corpo" class="divide-y divide-slate-800 text-slate-300">
                                        <!-- Preenchido via JS -->
                                    </tbody>
                                </table>
                            </div>
                        </div>

                    </div>
                </div>

                <!-- ================= ABA 2: VOLUME E DETALHES DE VENDAS ================= -->
                <div id="aba-p2" class="absolute inset-0 flex flex-col gap-6 overflow-y-auto scrollbar-hide pr-2 hidden">
                    <div class="grid grid-cols-3 gap-6 flex-1 min-h-[350px]">
                        <!-- Volume de vendas por horários -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-hourglass-half mr-2 text-cyan-400"></i>Volume por Horário</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartVolumeHorario"></canvas>
                            </div>
                        </div>
                        
                        <!-- Volume por Dia da Semana -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-calendar-day mr-2 text-indigo-400"></i>Volume por Dia da Semana</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartVolumeDiaSemana"></canvas>
                            </div>
                        </div>
                        
                        <!-- Volume por Tipo de Pagamento -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-money-check-dollar mr-2 text-emerald-400"></i>Tipo de Venda (Meio de Pagamento)</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartTipoPagamento"></canvas>
                            </div>
                        </div>
                    </div>
                    
                    <div class="grid grid-cols-2 gap-6 h-[320px]">
                        <!-- Parcelamento -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-layer-group mr-2 text-purple-400"></i>Quantidade de Parcelas</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartParcelas"></canvas>
                            </div>
                        </div>
                        
                        <!-- Bandeiras -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-credit-card mr-2 text-amber-400"></i>Bandeiras dos Cartões</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartBandeiras"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- ================= ABA 3: COMPARATIVO ENTRE LOJAS ================= -->
                <div id="aba-p3" class="absolute inset-0 flex flex-col gap-6 overflow-y-auto scrollbar-hide pr-2 hidden">
                    
                    <!-- Painel Superior de Seleção das Lojas -->
                    <div class="glass-card p-5 flex flex-col gap-4">
                        <div class="flex justify-between items-center">
                            <div>
                                <h4 class="font-bold text-slate-200"><i class="fa-solid fa-code-compare mr-2 text-cyan-400"></i>Selecione as Lojas para Comparar</h4>
                                <p class="text-xs text-slate-400">Escolha de 2 a 4 lojas para visualizar a comparação direta de indicadores.</p>
                            </div>
                            <span id="alertaComparacao" class="text-xs text-amber-400 font-semibold">Selecione pelo menos 2 lojas</span>
                        </div>
                        
                        <!-- Grid de Checkboxes de Lojas -->
                        <div id="containerCompararLojas" class="grid grid-cols-4 gap-3">
                            <!-- Preenchido via JS -->
                        </div>
                    </div>

                    <!-- Gráficos Comparativos -->
                    <div class="grid grid-cols-3 gap-6 flex-1 min-h-[400px]" id="graficosComparativoArea">
                        
                        <!-- Comparativo de Faturamento -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-brazilian-real-sign mr-2 text-cyan-400"></i>Faturamento</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartCompFaturamento"></canvas>
                            </div>
                        </div>
                        
                        <!-- Comparativo de Comissão -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-handshake-angle mr-2 text-indigo-400"></i>Comissão</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartCompComissao"></canvas>
                            </div>
                        </div>
                        
                        <!-- Comparativo de Quantidade de Vendas -->
                        <div class="glass-card p-5 flex flex-col">
                            <h4 class="font-bold text-slate-200 mb-4"><i class="fa-solid fa-cart-shopping mr-2 text-emerald-400"></i>Qtd. de Vendas</h4>
                            <div class="flex-1 relative">
                                <canvas id="chartCompVendas"></canvas>
                            </div>
                        </div>
                    </div>
                </div>

            </main>
        </div>

    </div>

    <!-- CONEXÃO E LÓGICA DE DADOS DENTRO DO CLIENTE (DADOS SIMULADOS DA API EMBUTIDOS) -->
    <script>
        // Dados injetados pelo Python
        const vendas = {{VENDAS_DATA}};
        const metas = {{METAS_DATA}};
        
        let filtros = {
            uf: "",
            cidade: "",
            loja: "",
            ano: "",
            mes: "",
            equipamento: "",
            pesquisa: ""
        };

        // Cache global dos gráficos para destruí-los/recriá-los
        let charts = {};

        // INICIALIZAÇÃO
        window.addEventListener('DOMContentLoaded', () => {
            popularFiltrosIniciais();
            limparFiltros();
            criarGridComparativo();
        });

        // 1. POPULAR SELETORES
        function popularFiltrosIniciais() {
            const ufs = [...new Set(vendas.map(v => v.uf))].sort();
            const equip = [...new Set(vendas.map(v => v.eq))].sort();
            
            const selectUF = document.getElementById('filtroUF');
            ufs.forEach(uf => {
                const opt = document.createElement('option');
                opt.value = uf;
                opt.textContent = uf;
                selectUF.appendChild(opt);
            });
            
            const selectEquip = document.getElementById('filtroEquipamento');
            equip.forEach(eq => {
                const opt = document.createElement('option');
                opt.value = eq;
                opt.textContent = eq;
                selectEquip.appendChild(opt);
            });
            
            atualizarLojasSelector();
        }

        function atualizarCidades() {
            const selectUF = document.getElementById('filtroUF').value;
            const selectCid = document.getElementById('filtroCidade');
            
            // Limpar cidades
            selectCid.innerHTML = '<option value="">Todas</option>';
            
            if (selectUF) {
                const cidadesFiltradas = [...new Set(vendas.filter(v => v.uf === selectUF).map(v => v.cid))].sort();
                cidadesFiltradas.forEach(cid => {
                    const opt = document.createElement('option');
                    opt.value = cid;
                    opt.textContent = cid;
                    selectCid.appendChild(opt);
                });
            }
            atualizarLojasSelector();
        }

        function atualizarLojasSelector() {
            const selectUF = document.getElementById('filtroUF').value;
            const selectCid = document.getElementById('filtroCidade').value;
            const selectLoja = document.getElementById('filtroLoja');
            
            selectLoja.innerHTML = '<option value="">Todas</option>';
            
            let filtradas = vendas;
            if (selectUF) filtradas = filtradas.filter(v => v.uf === selectUF);
            if (selectCid) filtradas = filtradas.filter(v => v.cid === selectCid);
            
            const lojas = [...new Set(filtradas.map(v => v.lj))].sort();
            lojas.forEach(lj => {
                const opt = document.createElement('option');
                opt.value = lj;
                opt.textContent = lj;
                selectLoja.appendChild(opt);
            });
        }

        // 2. APLICAÇÃO DE FILTROS E MÁQUINA DE BI
        function aplicarFiltros() {
            filtros.uf = document.getElementById('filtroUF').value;
            filtros.cidade = document.getElementById('filtroCidade').value;
            filtros.loja = document.getElementById('filtroLoja').value;
            filtros.ano = document.getElementById('filtroAno').value;
            filtros.mes = document.getElementById('filtroMes').value;
            filtros.equipamento = document.getElementById('filtroEquipamento').value;
            
            processarEMostrarResultados();
        }

        function filtrarPorPesquisa() {
            filtros.pesquisa = document.getElementById('searchLojaInput').value.toLowerCase().trim();
            processarEMostrarResultados();
        }

        function limparFiltros() {
            document.getElementById('filtroUF').value = "";
            document.getElementById('filtroCidade').value = "";
            document.getElementById('filtroLoja').value = "";
            document.getElementById('filtroAno').value = "";
            document.getElementById('filtroMes').value = "";
            document.getElementById('filtroEquipamento').value = "";
            document.getElementById('searchLojaInput').value = "";
            
            filtros = { uf: "", cidade: "", loja: "", ano: "", mes: "", equipamento: "", pesquisa: "" };
            
            atualizarCidades();
            processarEMostrarResultados();
        }

        function obterDadosFiltrados() {
            return vendas.filter(v => {
                if (filtros.uf && v.uf !== filtros.uf) return false;
                if (filtros.cidade && v.cid !== filtros.cidade) return false;
                if (filtros.loja && v.lj !== filtros.loja) return false;
                if (filtros.ano && v.dt.substring(0,4) !== filtros.ano) return false;
                if (filtros.mes && parseInt(v.dt.substring(5,7)) !== parseInt(filtros.mes)) return false;
                if (filtros.equipamento && v.eq !== filtros.equipamento) return false;
                if (filtros.pesquisa && !v.lj.toLowerCase().includes(filtros.pesquisa)) return false;
                return true;
            });
        }

        function processarEMostrarResultados() {
            const dados = obterDadosFiltrados();
            
            // Atualizar contagem no sidebar footer
            document.getElementById('totalRegistrosFiltro').textContent = `Exibindo ${dados.length.toLocaleString('pt-BR')} registros`;

            // Calcular KPIs
            const faturamento = dados.reduce((sum, v) => sum + v.fat, 0);
            const comissao = dados.reduce((sum, v) => sum + v.com, 0);
            const qtdVendas = dados.length;
            const ticketMedio = qtdVendas > 0 ? faturamento / qtdVendas : 0;
            
            // Formatar KPIS
            document.getElementById('kpi-faturamento').textContent = formatarMoeda(faturamento);
            document.getElementById('kpi-comissao').textContent = formatarMoeda(comissao);
            document.getElementById('kpi-quantidade').textContent = qtdVendas.toLocaleString('pt-BR');
            document.getElementById('kpi-ticket').textContent = formatarMoeda(ticketMedio);
            
            // KPI Meta Atingimento
            calcularAtingimentoMeta(dados, qtdVendas);

            // Renderizar gráficos da aba ativa
            renderizarGraficosAtivos(dados);
            
            // Atualizar Raio-X
            atualizarRaioXLoja(dados);
        }

        function formatarMoeda(val) {
            return val.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        }

        // CÁLCULO DE METAS MENSAL X REALIZADO
        function calcularAtingimentoMeta(dadosFiltrados, qtdRealizada) {
            // Filtrar metas baseado nas lojas, ano e mês selecionados
            let metasFiltradas = metas;
            
            if (filtros.loja) {
                metasFiltradas = metasFiltradas.filter(m => m.lj === filtros.loja);
            } else if (filtros.pesquisa) {
                metasFiltradas = metasFiltradas.filter(m => m.lj.toLowerCase().includes(filtros.pesquisa));
            } else if (filtros.uf) {
                // Obter lojas daquela UF
                const lojasUF = [...new Set(vendas.filter(v => v.uf === filtros.uf).map(v => v.lj))];
                metasFiltradas = metasFiltradas.filter(m => lojasUF.includes(m.lj));
            }
            
            if (filtros.ano) {
                metasFiltradas = metasFiltradas.filter(m => m.ano === parseInt(filtros.ano));
            }
            if (filtros.mes) {
                metasFiltradas = metasFiltradas.filter(m => m.mes === parseInt(filtros.mes));
            }
            
            const metaQtdTotal = metasFiltradas.reduce((sum, m) => sum + m.mq, 0);
            
            let percentual = 0;
            if (metaQtdTotal > 0) {
                percentual = Math.round((qtdRealizada / metaQtdTotal) * 100);
            }
            
            document.getElementById('kpi-meta-perc').textContent = `${percentual}%`;
            
            const statusEl = document.getElementById('kpi-meta-status');
            const progressEl = document.getElementById('kpi-meta-progress');
            
            progressEl.style.width = `${Math.min(percentual, 100)}%`;
            
            if (percentual >= 100) {
                statusEl.textContent = "Superado!";
                statusEl.className = "text-xxs px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20";
                progressEl.className = "bg-emerald-400 h-full rounded-full transition-all duration-500";
            } else if (percentual >= 80) {
                statusEl.textContent = "Quase lá";
                statusEl.className = "text-xxs px-1.5 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/20";
                progressEl.className = "bg-cyan-400 h-full rounded-full transition-all duration-500";
            } else {
                statusEl.textContent = "Abaixo";
                statusEl.className = "text-xxs px-1.5 py-0.5 rounded bg-amber-500/10 text-amber-400 border border-amber-400/20";
                progressEl.className = "bg-amber-400 h-full rounded-full transition-all duration-500";
            }
        }

        // RENDERIZAR GRÁFICOS BASEADOS NA ABA ATIVA
        let activeTab = "p1";
        function mudarAba(tabId) {
            document.getElementById(`aba-${activeTab}`).classList.add('hidden');
            document.getElementById(`btn-${activeTab}`).className = "px-4 py-2 text-sm font-semibold rounded-md text-slate-300 hover:text-slate-100 transition-all duration-300";
            
            activeTab = tabId;
            
            document.getElementById(`aba-${activeTab}`).classList.remove('hidden');
            document.getElementById(`btn-${activeTab}`).className = "px-4 py-2 text-sm font-semibold rounded-md bg-cyan-500 text-slate-950 transition-all duration-300";
            
            processarEMostrarResultados();
            
            if (tabId === "p3") {
                atualizarComparativoLojas();
            }
        }

        function irParaAbaDetalhesLojas() {
            // Simulação de drill-through. O clique leva para o comparativo de lojas
            mudarAba("p3");
        }

        function renderizarGraficosAtivos(dados) {
            if (activeTab === "p1") {
                renderAba1(dados);
            } else if (activeTab === "p2") {
                renderAba2(dados);
            } else if (activeTab === "p3") {
                // Atualizado dinamicamente pelo painel do comparativo
            }
        }

        // DESTROIR GRÁFICO EXISTENTE PARA EVITAR SOBREPOSIÇÃO
        function prepareCanvas(id) {
            if (charts[id]) {
                charts[id].destroy();
            }
            const canvas = document.getElementById(id);
            return canvas.getContext('2d');
        }

        // 3. ABA 1 - CONSTRUÇÃO DOS GRÁFICOS DO COCKPIT
        function renderAba1(dados) {
            // --- GRÁFICO 1: EVOLUÇÃO MENSAL VENDAS X META ---
            const ctxEvolucao = prepareCanvas('chartVendasMeta');
            
            // Agrupar vendas por Ano/Mês
            const vendasMensais = {};
            dados.forEach(v => {
                const chave = `${v.dt.substring(0, 7)}`; // AAAA-MM
                vendasMensais[chave] = (vendasMensais[chave] || 0) + 1;
            });
            
            // Agrupar metas do mesmo período filtrado
            const metasMensais = {};
            // Determinar quais lojas estão inclusas
            const lojasNoFiltro = [...new Set(dados.map(d => d.lj))];
            
            metas.forEach(m => {
                const chave = `${m.ano}-${String(m.mes).padStart(2, '0')}`;
                // Se filtramos loja, considera apenas a meta dela. Senão considera das lojas atualmente visíveis no filtro
                if (lojasNoFiltro.includes(m.lj)) {
                    metasMensais[chave] = (metasMensais[chave] || 0) + m.mq;
                }
            });
            
            const labelsOrdenados = Object.keys(vendasMensais).sort();
            const valoresVendas = labelsOrdenados.map(k => vendasMensais[k]);
            const valoresMetas = labelsOrdenados.map(k => metasMensais[k] || 0);
            
            // Formatar labels amigáveis
            const labelsAmigaveis = labelsOrdenados.map(l => {
                const partes = l.split('-');
                const meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"];
                return `${meses[parseInt(partes[1]) - 1]}/${partes[0].substring(2)}`;
            });

            charts['chartVendasMeta'] = new Chart(ctxEvolucao, {
                type: 'bar',
                data: {
                    labels: labelsAmigaveis,
                    datasets: [
                        {
                            label: 'Vendas Realizadas (Qtd)',
                            data: valoresVendas,
                            backgroundColor: 'rgba(34, 211, 238, 0.75)',
                            borderColor: 'rgba(34, 211, 238, 1)',
                            borderWidth: 1,
                            borderRadius: 4,
                            order: 2
                        },
                        {
                            label: 'Meta Mensal (Qtd)',
                            data: valoresMetas,
                            type: 'line',
                            borderColor: 'rgba(245, 158, 11, 1)',
                            backgroundColor: 'transparent',
                            borderWidth: 3,
                            pointBackgroundColor: 'rgba(245, 158, 11, 1)',
                            pointHoverRadius: 6,
                            tension: 0.2,
                            order: 1
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: '#94a3b8' } }
                    },
                    scales: {
                        y: { 
                            grid: { color: '#334155' },
                            ticks: { color: '#94a3b8' } 
                        },
                        x: { 
                            grid: { display: false },
                            ticks: { color: '#94a3b8' } 
                        }
                    }
                }
            });

            // --- GRÁFICO 2: TOP 10 LOJAS ---
            const ctxTopLojas = prepareCanvas('chartTopLojas');
            
            const faturamentoPorLoja = {};
            dados.forEach(v => {
                faturamentoPorLoja[v.lj] = (faturamentoPorLoja[v.lj] || 0) + v.fat;
            });
            
            const topLojas = Object.entries(faturamentoPorLoja)
                .sort((a, b) => b[1] - a[1])
                .slice(0, 10);
                
            const labelsTop = topLojas.map(t => t[0]);
            const valoresTop = topLojas.map(t => t[1]);

            charts['chartTopLojas'] = new Chart(ctxTopLojas, {
                type: 'bar',
                data: {
                    labels: labelsTop.map(l => l.replace("Loja ", "")),
                    datasets: [{
                        label: 'Faturamento (R$)',
                        data: valoresTop,
                        backgroundColor: 'rgba(99, 102, 241, 0.75)',
                        borderColor: 'rgba(99, 102, 241, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    }]
                },
                options: {
                    indexAxis: 'y',
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        x: { 
                            grid: { color: '#334155' },
                            ticks: { 
                                color: '#94a3b8',
                                callback: function(value) { return 'R$ ' + value.toLocaleString('pt-BR'); }
                            } 
                        },
                        y: { 
                            grid: { display: false },
                            ticks: { color: '#94a3b8' } 
                        }
                    },
                    // Simular drill-through clicando nas barras
                    onClick: (e, elements) => {
                        if (elements.length > 0) {
                            const index = elements[0].index;
                            const lojaSelecionada = labelsTop[index];
                            
                            // Selecionar essa loja no filtro lateral
                            document.getElementById('filtroLoja').value = lojaSelecionada;
                            aplicarFiltros();
                        }
                    }
                }
            });

            // --- GRÁFICO 3: DISTRIBUIÇÃO POR PRODUTO ---
            const ctxProduto = prepareCanvas('chartFaturamentoProduto');
            
            const fatPorProd = {};
            dados.forEach(v => {
                fatPorProd[v.pd] = (fatPorProd[v.pd] || 0) + v.fat;
            });
            
            const prods = Object.keys(fatPorProd);
            const valoresProd = Object.values(fatPorProd);

            charts['chartFaturamentoProduto'] = new Chart(ctxProduto, {
                type: 'doughnut',
                data: {
                    labels: prods,
                    datasets: [{
                        data: valoresProd,
                        backgroundColor: [
                            'rgba(34, 211, 238, 0.8)',   // TOTENS - Cyan
                            'rgba(99, 102, 241, 0.8)',   // SMART - Indigo
                            'rgba(168, 85, 247, 0.8)',   // CONSIGNADO - Purple
                            'rgba(16, 185, 129, 0.8)',   // PIX - Emerald
                            'rgba(245, 158, 11, 0.8)'    // PAY - Amber
                        ],
                        borderColor: '#1e293b',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { 
                            position: 'bottom',
                            labels: { color: '#94a3b8', boxWidth: 12, padding: 8 } 
                        }
                    }
                }
            });
        }

        // RAIO-X DETALHADO DA LOJA SELECIONADA
        function atualizarRaioXLoja(dadosFiltrados) {
            const nomeLoja = filtros.loja || (filtros.pesquisa ? `Filtradas (${filtros.pesquisa})` : "Todas as Lojas (Geral)");
            document.getElementById('raiox-loja-nome').textContent = nomeLoja;
            
            // Qtd Equipamentos (número de equipamentos distintos vendidos/usados)
            const equips = [...new Set(dadosFiltrados.map(d => d.eq))].length;
            document.getElementById('raiox-equipamentos').textContent = equips;
            
            // Faturamento Parcelado (soma de faturamento onde parcelas > 1)
            const fatParcelado = dadosFiltrados.filter(d => d.pc > 1).reduce((sum, d) => sum + d.fat, 0);
            document.getElementById('raiox-parcelado').textContent = formatarMoeda(fatParcelado);
            
            // Qtd Transações
            document.getElementById('raiox-transacoes').textContent = dadosFiltrados.length.toLocaleString('pt-BR');
            
            // % Meta (cálculo de meta anual aproximado)
            let metasFiltradas = metas;
            if (filtros.loja) metasFiltradas = metasFiltradas.filter(m => m.lj === filtros.loja);
            const somaMetas = metasFiltradas.reduce((sum, m) => sum + m.mq, 0);
            const percMeta = somaMetas > 0 ? Math.round((dadosFiltrados.length / somaMetas) * 100) : 0;
            document.getElementById('raiox-meta-perc').textContent = `${percMeta}%`;

            // Tabela por produto da loja
            const produtosDisponiveis = ["TOTENS", "SMART", "CONSIGNADO", "PIX", "PAY"];
            const corpoTabela = document.getElementById('raiox-tabela-corpo');
            corpoTabela.innerHTML = "";
            
            produtosDisponiveis.forEach(prod => {
                const itensProd = dadosFiltrados.filter(d => d.pd === prod);
                const qtd = itensProd.length;
                const faturamento = itensProd.reduce((sum, d) => sum + d.fat, 0);
                const comissao = itensProd.reduce((sum, d) => sum + d.com, 0);
                const ticket = qtd > 0 ? faturamento / qtd : 0;
                
                const tr = document.createElement('tr');
                tr.className = "hover:bg-slate-800/50 transition-colors";
                tr.innerHTML = `
                    <td class="p-2 border-b border-slate-800 font-semibold text-slate-200">${prod}</td>
                    <td class="p-2 border-b border-slate-800 text-right">${qtd.toLocaleString('pt-BR')}</td>
                    <td class="p-2 border-b border-slate-800 text-right">${formatarMoeda(faturamento)}</td>
                    <td class="p-2 border-b border-slate-800 text-right">${formatarMoeda(comissao)}</td>
                    <td class="p-2 border-b border-slate-800 text-right text-slate-400">${formatarMoeda(ticket)}</td>
                `;
                corpoTabela.appendChild(tr);
            });
        }

        // 4. ABA 2 - CONSTRUÇÃO DOS GRÁFICOS DE VOLUME & HISTÓRICO
        function renderAba2(dados) {
            // --- GRÁFICO 1: VOLUME POR HORA ---
            const ctxHora = prepareCanvas('chartVolumeHorario');
            const horas = Array.from({length: 24}, (_, i) => i);
            const volPorHora = Array(24).fill(0);
            
            dados.forEach(d => {
                volPorHora[d.h] += 1;
            });
            
            // Filtrar apenas o horário de funcionamento comercial no eixo X para ficar legível (8h às 22h)
            const horasComercial = horas.slice(8, 22);
            const volComercial = volPorHora.slice(8, 22);

            charts['chartVolumeHorario'] = new Chart(ctxHora, {
                type: 'line',
                data: {
                    labels: horasComercial.map(h => `${h}:00`),
                    datasets: [{
                        label: 'Vendas por Horário (Qtd)',
                        data: volComercial,
                        borderColor: '#22d3ee',
                        backgroundColor: 'rgba(34, 211, 238, 0.1)',
                        fill: true,
                        tension: 0.4,
                        borderWidth: 2,
                        pointBackgroundColor: '#22d3ee'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } },
                        x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
                    }
                }
            });

            // --- GRÁFICO 2: VOLUME POR DIA DA SEMANA ---
            const ctxDia = prepareCanvas('chartVolumeDiaSemana');
            const diasOrdenados = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
            const diasPT = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"];
            const volPorDia = Array(7).fill(0);
            
            dados.forEach(d => {
                const idx = diasOrdenados.indexOf(d.dt ? new Date(d.dt).toLocaleDateString('en-US', {weekday: 'long'}) : d.dia_semana);
                if (idx !== -1) volPorDia[idx] += 1;
            });

            charts['chartVolumeDiaSemana'] = new Chart(ctxDia, {
                type: 'bar',
                data: {
                    labels: diasPT,
                    datasets: [{
                        label: 'Vendas',
                        data: volPorDia,
                        backgroundColor: 'rgba(99, 102, 241, 0.75)',
                        borderColor: 'rgba(99, 102, 241, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } },
                        x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
                    }
                }
            });

            // --- GRÁFICO 3: TIPO DE PAGAMENTO (TIPO DE VENDA) ---
            const ctxTipo = prepareCanvas('chartTipoPagamento');
            const tipos = {};
            dados.forEach(d => {
                tipos[d.tp] = (tipos[d.tp] || 0) + 1;
            });

            charts['chartTipoPagamento'] = new Chart(ctxTipo, {
                type: 'pie',
                data: {
                    labels: Object.keys(tipos),
                    datasets: [{
                        data: Object.values(tipos),
                        backgroundColor: [
                            'rgba(16, 185, 129, 0.8)', // Pix/Débito
                            'rgba(99, 102, 241, 0.8)', // Crédito
                            'rgba(245, 158, 11, 0.8)', // Parcelado
                            'rgba(168, 85, 247, 0.8)', // Consignado
                            'rgba(239, 68, 68, 0.8)'   // Débito original
                        ],
                        borderColor: '#1e293b',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom', labels: { color: '#94a3b8', boxWidth: 12 } }
                    }
                }
            });

            // --- GRÁFICO 4: QUANTIDADE DE PARCELAS ---
            const ctxParcelas = prepareCanvas('chartParcelas');
            const parcelasDist = {};
            // Filtrar apenas vendas de crédito parcelado
            dados.filter(d => d.pc > 1).forEach(d => {
                parcelasDist[`${d.pc}x`] = (parcelasDist[`${d.pc}x`] || 0) + 1;
            });
            
            const labelsParc = Object.keys(parcelasDist).sort((a,b) => parseInt(a) - parseInt(b));
            const valoresParc = labelsParc.map(l => parcelasDist[l]);

            charts['chartParcelas'] = new Chart(ctxParcelas, {
                type: 'bar',
                data: {
                    labels: labelsParc,
                    datasets: [{
                        label: 'Vendas Parceladas (Qtd)',
                        data: valoresParc,
                        backgroundColor: 'rgba(168, 85, 247, 0.75)',
                        borderColor: 'rgba(168, 85, 247, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { grid: { color: '#334155' }, ticks: { color: '#94a3b8' } },
                        x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
                    }
                }
            });

            // --- GRÁFICO 5: BANDEIRAS DOS CARTÕES ---
            const ctxBandeiras = prepareCanvas('chartBandeiras');
            const bands = {};
            // Filtrar apenas onde há bandeira
            dados.filter(d => d.bd !== "Não se aplica").forEach(d => {
                bands[d.bd] = (bands[d.bd] || 0) + 1;
            });

            charts['chartBandeiras'] = new Chart(ctxBandeiras, {
                type: 'doughnut',
                data: {
                    labels: Object.keys(bands),
                    datasets: [{
                        data: Object.values(bands),
                        backgroundColor: [
                            'rgba(34, 211, 238, 0.8)',
                            'rgba(245, 158, 11, 0.8)',
                            'rgba(16, 185, 129, 0.8)',
                            'rgba(239, 68, 68, 0.8)'
                        ],
                        borderColor: '#1e293b',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'right', labels: { color: '#94a3b8', boxWidth: 12 } }
                    }
                }
            });
        }

        // 5. ABA 3 - PROCESSAMENTO E GRÁFICOS DO COMPARATIVO
        let lojasCompararSelecionadas = [];
        
        function criarGridComparativo() {
            const container = document.getElementById('containerCompararLojas');
            container.innerHTML = "";
            
            const lojas = [...new Set(vendas.map(v => v.lj))].sort();
            
            lojas.forEach((lj, idx) => {
                const div = document.createElement('div');
                div.className = "flex items-center gap-2 bg-slate-800/40 p-2 rounded border border-slate-700/50 hover:bg-slate-800 transition-colors";
                div.innerHTML = `
                    <input type="checkbox" id="chk-loja-${idx}" value="${lj}" onchange="toggleLojaComparativo(this)"
                           class="w-4 h-4 rounded text-cyan-500 focus:ring-cyan-500 bg-slate-900 border-slate-700">
                    <label for="chk-loja-${idx}" class="text-xs text-slate-300 font-medium cursor-pointer select-none truncate">${lj.replace("Loja ", "")}</label>
                `;
                container.appendChild(div);
            });
            
            // Pré-selecionar as 2 primeiras
            setTimeout(() => {
                if (lojas.length >= 2) {
                    document.getElementById('chk-loja-0').checked = true;
                    document.getElementById('chk-loja-1').checked = true;
                    toggleLojaComparativo(document.getElementById('chk-loja-0'));
                    toggleLojaComparativo(document.getElementById('chk-loja-1'));
                }
            }, 100);
        }

        function toggleLojaComparativo(checkbox) {
            const lj = checkbox.value;
            if (checkbox.checked) {
                if (lojasCompararSelecionadas.length >= 4) {
                    checkbox.checked = false;
                    alert("Você pode selecionar no máximo 4 lojas para comparação.");
                    return;
                }
                if (!lojasCompararSelecionadas.includes(lj)) {
                    lojasCompararSelecionadas.push(lj);
                }
            } else {
                lojasCompararSelecionadas = lojasCompararSelecionadas.filter(l => l !== lj);
            }
            
            atualizarComparativoLojas();
        }

        function atualizarComparativoLojas() {
            const alerta = document.getElementById('alertaComparacao');
            const areaGraficos = document.getElementById('graficosComparativoArea');
            
            if (lojasCompararSelecionadas.length < 2) {
                alerta.textContent = "Selecione pelo menos 2 lojas (Máximo 4)";
                alerta.className = "text-xs text-amber-400 font-semibold";
                areaGraficos.style.opacity = 0.2;
                areaGraficos.style.pointerEvents = 'none';
                return;
            }
            
            alerta.textContent = `${lojasCompararSelecionadas.length} lojas selecionadas para comparação`;
            alerta.className = "text-xs text-cyan-400 font-semibold";
            areaGraficos.style.opacity = 1;
            areaGraficos.style.pointerEvents = 'auto';
            
            // Gerar os dados de comparação
            // Filtrar vendas apenas das lojas selecionadas
            const dadosComp = vendas.filter(v => lojasCompararSelecionadas.includes(v.lj));
            
            // Faturamento por loja
            const fat = {};
            const com = {};
            const qtd = {};
            
            lojasCompararSelecionadas.forEach(l => {
                fat[l] = 0;
                com[l] = 0;
                qtd[l] = 0;
            });
            
            dadosComp.forEach(v => {
                fat[v.lj] += v.fat;
                com[v.lj] += v.com;
                qtd[v.lj] += 1;
            });
            
            const labels = lojasCompararSelecionadas.map(l => l.replace("Loja ", ""));
            const datasetFat = lojasCompararSelecionadas.map(l => fat[l]);
            const datasetCom = lojasCompararSelecionadas.map(l => com[l]);
            const datasetQtd = lojasCompararSelecionadas.map(l => qtd[l]);
            
            // Renderizar gráficos comparativos
            renderGraficoComp('chartCompFaturamento', labels, datasetFat, 'Faturamento (R$)', 'rgba(34, 211, 238, 0.75)', 'rgba(34, 211, 238, 1)', true);
            renderGraficoComp('chartCompComissao', labels, datasetCom, 'Comissão (R$)', 'rgba(99, 102, 241, 0.75)', 'rgba(99, 102, 241, 1)', true);
            renderGraficoComp('chartCompVendas', labels, datasetQtd, 'Quantidade Vendas', 'rgba(16, 185, 129, 0.75)', 'rgba(16, 185, 129, 1)', false);
        }

        function renderGraficoComp(id, labels, data, labelName, bgColor, borderColor, isCurrency) {
            const ctx = prepareCanvas(id);
            charts[id] = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: labelName,
                        data: data,
                        backgroundColor: bgColor,
                        borderColor: borderColor,
                        borderWidth: 1,
                        borderRadius: 4,
                        barThickness: 40
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { 
                            grid: { color: '#334155' }, 
                            ticks: { 
                                color: '#94a3b8',
                                callback: function(value) {
                                    return isCurrency ? 'R$ ' + value.toLocaleString('pt-BR') : value.toLocaleString('pt-BR');
                                }
                            } 
                        },
                        x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
                    }
                }
            });
        }
    </script>
</body>
</html>
"""
    
    # Injetar os JSONs no HTML
    html_filled = html_content.replace("{{VENDAS_DATA}}", vendas_json).replace("{{METAS_DATA}}", metas_json)
    
    # Salvar arquivo HTML final
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_filled)
        
    print(f"Dashboard dinâmico compilado com sucesso e salvo em {output_html_path}!")

if __name__ == "__main__":
    build_dashboard()
