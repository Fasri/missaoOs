import streamlit as st
import os
import time
from datetime import date, datetime, timedelta
import pandas as pd
import plotly.express as px

# Importa o módulo do banco de dados local
import database as db

# Inicializa o banco de dados e cria hábitos padrão
db.inicializar_banco()

# --- CONFIGURAÇÕES DE PÁGINA ---
st.set_page_config(
    page_title="MissionOS - TDAH Productivity",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CARREGA E INJETA ESTILOS PERSONALIZADOS ---
def carregar_css():
    css_path = "styles.css"
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)

carregar_css()

# --- CONTROLE DE SESSÃO DO CONFETE ---
if "disparar_confete" not in st.session_state:
    st.session_state.disparar_confete = False

def ativar_confete():
    st.session_state.disparar_confete = True

def renderizar_confete():
    if st.session_state.disparar_confete:
        st.components.v1.html(
            """
            <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js"></script>
            <script>
                setTimeout(function() {
                    confetti({
                        particleCount: 180,
                        spread: 90,
                        origin: { y: 0.5 },
                        colors: ['#66FCF1', '#FF9F1C', '#06D6A0', '#FF5A5F']
                    });
                }, 100);
            </script>
            """,
            height=0,
            width=0,
        )
        st.session_state.disparar_confete = False

# Renderiza confete caso esteja ativo no estado da sessão
renderizar_confete()

# --- CRIAÇÃO DO MENU DE NAVEGAÇÃO E SIDEBAR ---
with st.sidebar:
    st.markdown("<h2 style='color:#66FCF1; font-weight:800; letter-spacing:1.5px; margin-top:10px; margin-bottom:5px; text-align:center;'>MISSION OS</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8E9AAF; font-size:10px; margin-top:0; text-align:center; letter-spacing:1px;'>COCKPIT DE CONTROLE</p>", unsafe_allow_html=True)
    st.markdown("<hr style='border-color: rgba(102, 252, 241, 0.15); margin: 15px 0;'>", unsafe_allow_html=True)
    
    # Obtém dados da pontuação diária e nível do ranking para o Resumo Rápido (Pedido 1)
    pontuacao = db.obter_pontuacao_diaria()
    nivel, progresso, max_pontos = db.calcular_nivel(pontuacao["total"])
    
    # Define a classe do badge com base no nível
    if "Sobrevivência" in nivel:
        badge_class = "badge-sobrevivencia"
    elif "Soldado" in nivel:
        badge_class = "badge-soldado"
    elif "Operador" in nivel:
        badge_class = "badge-operador"
    elif "Elite" in nivel:
        badge_class = "badge-elite"
    else:
        badge_class = "badge-brutal"
        
    st.markdown(f"""
        <div style='background: rgba(31, 40, 51, 0.25); border: 1px solid rgba(102, 252, 241, 0.1); padding: 12px; margin-bottom: 12px; border-radius: 2px; text-align: center;'>
            <div style='font-size: 8px; color: #8E9AAF; font-weight: 800; letter-spacing: 1px; margin-bottom: 6px; text-transform: uppercase;'>Operador Ativo</div>
            <div style='margin-bottom: 8px;'><span class='badge-ranking {badge_class}' style='font-size: 11px; padding: 4px 10px;'>{nivel}</span></div>
            <div style='font-size: 11px; color: #FFFFFF; font-weight: 600; margin-bottom: 4px;'>Pontos Diários: {pontuacao['total']} / {max_pontos} pts</div>
        </div>
    """, unsafe_allow_html=True)
    st.progress(progresso)
    
    st.markdown("<hr style='border-color: rgba(255, 255, 255, 0.05); margin: 15px 0;'>", unsafe_allow_html=True)
    
    opcao_menu = st.radio(
        "Navegação",
        ["📊 Dashboard Operacional", "⚡ Missões & Hábitos", "⏱️ Temporizador Pomodoro"],
        label_visibility="collapsed"
    )

# --- CABEÇALHO PRINCIPAL DA ÁREA DE TRABALHO ---
col_logo, col_desc = st.columns([8, 4])
with col_logo:
    st.markdown("<h1 class='header-titulo'>MISSION OS</h1>", unsafe_allow_html=True)
    st.markdown(f"<p class='sub-titulo'>SISTEMA OPERACIONAL TÁTICO | {opcao_menu.upper()}</p>", unsafe_allow_html=True)
with col_desc:
    hoje_formatado = datetime.now().strftime("%A, %d de %B de %Y").upper()
    st.markdown(f"<div class='header-date'>{hoje_formatado}</div>", unsafe_allow_html=True)

st.markdown("<hr style='border-color: rgba(102, 252, 241, 0.1); margin-top: 0; margin-bottom: 25px;'>", unsafe_allow_html=True)

# --- RENDERIZAÇÃO DA PÁGINA SELECIONADA ---

if opcao_menu == "📊 Dashboard Operacional":
    # Dashboard com layout amplo em duas colunas/linhas
    col_dash1, col_dash2 = st.columns([5, 7])
    
    with col_dash1:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; color:#66FCF1; font-weight:600;'>PERFIL DO OPERADOR</h3>", unsafe_allow_html=True)
            st.markdown(f"""
                <div style='margin-bottom: 15px;'>
                    <span class='badge-ranking {badge_class}'>{nivel}</span>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
                <div style='margin-bottom: 5px; font-weight: 600; font-size: 14px;'>
                    Progresso de Nível ({pontuacao['total']} / {max_pontos} pts)
                </div>
            """, unsafe_allow_html=True)
            st.progress(progresso)
            
            st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 15px 0;'>", unsafe_allow_html=True)
            
            st.markdown("<h5 style='margin-top:0; color:#C5C6C7;'>Distribuição de Dopamina Diária</h5>", unsafe_allow_html=True)
            dopamina_html = f"""
            <div class="dopamine-grid">
                <div class="dopamine-card">
                    <span class="dopamine-icon">⚡</span>
                    <span class="dopamine-label">Missões</span>
                    <span class="dopamine-value">+{pontuacao['missoes_diarias'] + pontuacao['missoes_semanais']} pts</span>
                </div>
                <div class="dopamine-card">
                    <span class="dopamine-icon">🔥</span>
                    <span class="dopamine-label">Hábitos</span>
                    <span class="dopamine-value">+{pontuacao['habitos']} pts</span>
                </div>
                <div class="dopamine-card">
                    <span class="dopamine-icon">⏱️</span>
                    <span class="dopamine-label">Pomodoros</span>
                    <span class="dopamine-value">+{pontuacao['pomodoros']} pts</span>
                </div>
                <div class="dopamine-card active">
                    <span class="dopamine-icon">🎯</span>
                    <span class="dopamine-label">Total</span>
                    <span class="dopamine-value">{pontuacao['total']} pts</span>
                </div>
            </div>
            """
            st.markdown(dopamina_html, unsafe_allow_html=True)
            
    with col_dash2:
        with st.container(border=True):
            st.markdown("<h4 style='margin-top:0; color:#66FCF1; font-weight:600;'>CONSISTÊNCIA OPERACIONAL (ÚLTIMOS 7 DIAS)</h4>", unsafe_allow_html=True)
            
            historico_dias = db.obter_historico_pontuacao_ultimos_dias(7)
            df_hist = pd.DataFrame(historico_dias)
            
            if not df_hist.empty and df_hist["pontos"].sum() > 0:
                fig = px.bar(
                    df_hist,
                    x="data",
                    y="pontos",
                    labels={"data": "Dia", "pontos": "Pontos"},
                    template="plotly_dark",
                    color_discrete_sequence=['#66FCF1']
                )
                fig.update_traces(
                    marker_line_color='#FF9F1C',
                    marker_line_width=1.5,
                    opacity=0.85,
                    hovertemplate="Dia: %{x}<br>Pontos: %{y}"
                )
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=200,
                    xaxis=dict(showgrid=False, tickangle=0),
                    yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', title="")
                )
                st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
            else:
                st.markdown(
                    "<p style='color:#8E9AAF; font-style:italic; font-size:13px; text-align:center; padding: 40px 0;'>"
                    "Ainda sem operações registradas esta semana. Conclua missões ou hábitos para gerar dados!"
                    "</p>",
                    unsafe_allow_html=True
                )
                
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
    
    # Bloco de Métricas Operacionais na linha inferior (Tela cheia para Grid responsivo)
    with st.container(border=True):
        st.markdown("<h4 style='margin-top:0; color:#66FCF1; font-weight:600;'>📈 MÉTRICAS OPERACIONAIS</h4>", unsafe_allow_html=True)
        metricas = db.obter_metricas_analiticas()
        
        metrics_html = f"""
        <div class="metrics-grid">
            <div class='metric-card'>
                <div class='metric-label'>Hábitos</div>
                <div class='metric-value'>{metricas['taxa_habitos']:.1f}%</div>
                <div class='metric-target'>🎯 Consistência</div>
            </div>
            <div class='metric-card'>
                <div class='metric-label'>Streak Média</div>
                <div class='metric-value'>{metricas['streak_media']:.1f}d</div>
                <div class='metric-target'>🎯 Disciplina</div>
            </div>
            <div class='metric-card'>
                <div class='metric-label'>Pomodoros/Dia</div>
                <div class='metric-value'>{metricas['pomodoros_dia']:.1f}</div>
                <div class='metric-target'>🎯 Foco</div>
            </div>
            <div class='metric-card'>
                <div class='metric-label'>Missões Concluídas</div>
                <div class='metric-value'>{metricas['missoes_concluidas']}</div>
                <div class='metric-target'>🎯 Execução</div>
            </div>
        </div>
        """
        st.markdown(metrics_html, unsafe_allow_html=True)

elif opcao_menu == "⚡ Missões & Hábitos":
    # Divide a tela principal em duas colunas: Missões (Esquerda) e Hábitos (Direita)
    col_mis, col_hab = st.columns([7, 5])
    
    with col_mis:
        with st.container(border=True):
            col_tab1, col_tab2 = st.columns([6, 4])
            with col_tab1:
                st.markdown("<h3 style='margin-top:0; color:#66FCF1; font-weight:600;'>CENTRO DE MISSÕES</h3>", unsafe_allow_html=True)
            with col_tab2:
                tipo_missao = st.radio("Tipo de Foco", ["Diárias", "Semanais", "Todas"], horizontal=True, label_visibility="collapsed")
            
            tipo_filtro = "diaria" if tipo_missao == "Diárias" else ("semanal" if tipo_missao == "Semanais" else "diaria")
            st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 10px 0;'>", unsafe_allow_html=True)
            
            # Cadastro de Missões
            with st.expander("➕ DESIGNAR NOVA MISSÃO (TDAH Friendly - Poucas Decisões)"):
                with st.form("form_nova_missao", clear_on_submit=True):
                    col_cad1, col_cad2 = st.columns([7, 3])
                    with col_cad1:
                        titulo = st.text_input("Nome da Missão", placeholder="O que precisa ser executado agora?", max_chars=80)
                    with col_cad2:
                        categoria = st.selectbox("Categoria", ["Trabalho ⚙️", "Estudos 📚", "Saúde/Esporte ⚡", "Rotina/Pessoal 🔒"])
                        
                    col_cad3, col_cad4 = st.columns([5, 5])
                    with col_cad3:
                        pontos = st.slider("Recompensa (Pontos)", min_value=10, max_value=50, value=20, step=10, help="Mais difícil = Mais dopamina!")
                    with col_cad4:
                        tipo_cadastro = st.selectbox("Frequência", ["diaria", "semanal"], index=0 if tipo_filtro == "diaria" else 1)
                        
                    btn_sub = st.form_submit_button("Lançar Missão no Painel 🚀")
                    if btn_sub:
                        if titulo.strip():
                            db.adicionar_missao(titulo.strip(), categoria, pontos, tipo_cadastro)
                            st.toast("Missão integrada com sucesso! Foco total!", icon="🚀")
                            st.rerun()
                        else:
                            st.error("Designe um nome/título para a missão antes de lançar!")
                            
            # Listagem de Missões
            if tipo_missao == "Diárias":
                missoes = db.obter_missoes_do_dia()
            elif tipo_missao == "Semanais":
                missoes = db.obter_missoes_semanais()
            else:
                missoes = db.obter_todas_missoes()
                
            if not missoes:
                st.markdown(
                    f"<p style='color:#8E9AAF; font-style:italic; text-align:center; padding: 40px 0;'>"
                    f"Nenhuma missão {tipo_missao.lower()} pendente. Adicione uma no formulário acima!"
                    "</p>",
                    unsafe_allow_html=True
                )
            else:
                for missao in missoes:
                    is_concluida = bool(missao["status"])
                    
                    col_chk, col_info, col_del = st.columns([1, 10, 1])
                    
                    with col_chk:
                        chk_key = f"chk_mis_{missao['id']}"
                        chk_value = st.checkbox("", value=is_concluida, key=chk_key, label_visibility="collapsed")
                        if chk_value != is_concluida:
                            db.concluir_missao(missao["id"], 1 if chk_value else 0)
                            if chk_value:
                                st.toast(f"Missão Concluída! +{missao['pontos']} Pontos de Dopamina!", icon="🔥")
                                ativar_confete()
                            st.rerun()
                            
                    with col_info:
                        titulo_styled = f"<s>{missao['titulo']}</s>" if is_concluida else missao["titulo"]
                        cor_categoria = "rgba(102, 252, 241, 0.6)" if not is_concluida else "#8E9AAF"
                        tipo_badge = f" | {missao['tipo'].upper()}" if tipo_missao == "Todas" else ""
                        st.markdown(f"""
                            <div style='padding-top: 2px; opacity: {"0.5" if is_concluida else "1.0"}; transition: opacity 0.3s ease;'>
                                <strong style='font-size: 16px; color: {"#FFFFFF" if not is_concluida else "#8E9AAF"};'>{titulo_styled}</strong><br>
                                <span style='font-size: 12px; color: {cor_categoria}; font-weight:600;'>{missao['categoria']}{tipo_badge}</span>
                                <span style='font-size: 12px; color: {"#FF9F1C" if not is_concluida else "#8E9AAF"}; font-weight:bold; margin-left: 10px;'>+{missao['pontos']} pts</span>
                            </div>
                        """, unsafe_allow_html=True)
                        
                    with col_del:
                        del_btn = st.button("🗑️", key=f"del_mis_{missao['id']}", help="Excluir missão permanentemente")
                        if del_btn:
                            db.excluir_missao(missao["id"])
                            st.toast("Missão abortada e excluída.", icon="🗑️")
                            st.rerun()
                    
                    st.markdown("<hr style='border-color: rgba(255,255,255,0.03); margin: 8px 0;'>", unsafe_allow_html=True)

    with col_hab:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; color:#66FCF1; font-weight:600;'>HÁBITOS NÃO NEGOCIÁVEIS</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #8E9AAF; font-size:12px; margin-top:-5px;'>Cálculo de Streak ativo. Cada hábito concluído concede +5 pts diariamente.</p>", unsafe_allow_html=True)
            st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 10px 0 15px 0;'>", unsafe_allow_html=True)
            
            habitos_hoje = db.obter_status_habitos_do_dia()
            
            for habito in habitos_hoje:
                is_concluido = bool(habito["concluido"])
                streak = db.calcular_streak_habito(habito["habito_id"])
                
                col_hab_chk, col_hab_txt, col_hab_str = st.columns([1, 8, 3])
                
                with col_hab_chk:
                    chk_hab_key = f"chk_hab_{habito['habito_id']}"
                    chk_hab_val = st.checkbox("", value=is_concluido, key=chk_hab_key, label_visibility="collapsed")
                    if chk_hab_val != is_concluido:
                        db.marcar_habito(habito["habito_id"], chk_hab_val)
                        if chk_hab_val:
                            st.toast(f"Consistência de Hábito marcada! +5 Pontos! 🔥", icon="🚀")
                            ativar_confete()
                        st.rerun()
                        
                with col_hab_txt:
                    nome_styled = f"<s>{habito['nome']}</s>" if is_concluido else habito['nome']
                    st.markdown(f"""
                        <div style='opacity: {"0.5" if is_concluido else "1.0"}; transition: opacity 0.3s ease;'>
                            <strong style='font-size: 15px; color: {"#FFFFFF" if not is_concluido else "#06D6A0"};'>{nome_styled}</strong>
                        </div>
                    """, unsafe_allow_html=True)
                    
                with col_hab_str:
                    streak_color = "#FF9F1C" if streak > 0 else "#8E9AAF"
                    st.markdown(f"""
                        <div style='text-align: right; opacity: {"0.5" if is_concluido else "1.0"}; transition: opacity 0.3s ease;'>
                            <span style='color: {streak_color}; font-weight: bold; font-size: 13px;'>🔥 {streak}d</span>
                        </div>
                    """, unsafe_allow_html=True)
                    
                st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

else:
    # Temporizador Pomodoro centralizado com largura de foco
    col_pomo_left, col_pomo_center, col_pomo_right = st.columns([3, 6, 3])
    
    with col_pomo_center:
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; color:#FF5A5F; font-weight:600; text-align:center;'>BLOCO DE FOCO (POMODORO)</h3>", unsafe_allow_html=True)
            st.markdown("<p style='color: #8E9AAF; font-size:12px; margin-top:-5px; text-align:center;'>Foco tático ativo. A conclusão da sessão garante +5 pontos por ciclo.</p>", unsafe_allow_html=True)
            st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 10px 0 15px 0;'>", unsafe_allow_html=True)
            
            cat_pomo = st.selectbox("Foco em:", ["Estudo 📚", "Engenharia de Dados ⚙️", "Trabalho 🔒", "Escrever Código 💻"])
            
            col_pomo_cfg1, col_pomo_cfg2 = st.columns([7, 5])
            with col_pomo_cfg1:
                tempo_selecionado = st.selectbox("Duração do Bloco:", ["25 min (Pausa: 5 min)", "50 min (Pausa: 10 min)"])
            with col_pomo_cfg2:
                ciclos_planejados = st.number_input("Ciclos:", min_value=1, max_value=10, value=4, step=1)
                
            if "25 min" in tempo_selecionado:
                minutos_foco = 25
                minutos_pausa = 5
            else:
                minutos_foco = 50
                minutos_pausa = 10
                
            som_url = "https://actions.google.com/sounds/v1/alarms/digital_watch_alarm_long.ogg"
            
            # Carrega o CSS para injetar diretamente no iframe (isolamento do st.components)
            css_iframe_content = ""
            css_path = "styles.css"
            if os.path.exists(css_path):
                with open(css_path, "r", encoding="utf-8") as f:
                    css_iframe_content = f.read()
            
            pomo_html = f"""
            <div id="pomodoro-cube-container">
                <!-- O Cubo Físico -->
                <div id="pomodoro-physical-cube">
                    <!-- Face Superior Decorativa -->
                    <div class="cube-top-label">25 MIN</div>
                    
                    <!-- Face Lateral Direita Decorativa -->
                    <div class="cube-right-label">50 MIN</div>
                    
                    <!-- Display LCD Redondo -->
                    <div id="pomodoro-round-display">
                        <!-- Glare de Vidro -->
                        <div class="display-glass-glare"></div>
                        
                        <!-- Grade de Ticks Radiais -->
                        <div id="hud-ticks-container"></div>
                        
                        <div class="display-content">
                            <!-- Top Meta: Bateria e Som -->
                            <div class="display-top-meta">
                                <span class="battery-icon" title="Carga de Dopamina">
                                    <span class="battery-body">
                                        <span class="battery-charge"></span>
                                    </span>
                                    <span class="battery-tip"></span>
                                    <span class="battery-lightning">⚡</span>
                                </span>
                                
                                <span id="sound-toggle-btn" class="sound-icon active" onclick="toggleMute()">
                                    <svg viewBox="0 0 24 24" width="12" height="12">
                                        <path fill="currentColor" d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/>
                                    </svg>
                                </span>
                            </div>
                            
                            <!-- Tempo Digital de 7 Segmentos -->
                            <div id="timer-time" class="digital-time-display">
                                {minutos_foco:02d} 00
                            </div>
                            
                            <!-- Sub-labels LCD -->
                            <div id="timer-label" class="digital-label">FOCO</div>
                            <div id="timer-cycle" class="digital-cycle">CICLO 1/{ciclos_planejados}</div>
                        </div>
                    </div>
                </div>
                
                <!-- Sombra do Cubo na Mesa -->
                <div class="cube-shadow"></div>
                
                <!-- Controles Físicos do Cockpit -->
                <div class="control-panel">
                    <button id="btn-start" class="cube-btn-primary" onclick="toggleTimer()">INICIAR</button>
                    <button id="btn-reset" class="cube-btn-secondary" onclick="resetTimer()">RESETAR</button>
                </div>
                
                <audio id="alarm-sound" src="{som_url}" preload="auto"></audio>
            </div>
            
            <script>
                var timerInterv;
                var minutosFoco = {minutos_foco};
                var minutosPausa = {minutos_pausa};
                var totalCiclos = {ciclos_planejados};
                
                var cicloAtual = 1;
                var modo = 'foco'; // 'foco' ou 'pausa'
                var somAtivo = true;
                
                var segundosTotais = minutosFoco * 60;
                var segundosRestantes = segundosTotais;
                var rodando = false;
                
                var timerTimeDiv = document.getElementById("timer-time");
                var timerLabelDiv = document.getElementById("timer-label");
                var timerCycleDiv = document.getElementById("timer-cycle");
                var ticksContainer = document.getElementById("hud-ticks-container");
                var btnStart = document.getElementById("btn-start");
                var soundToggleBtn = document.getElementById("sound-toggle-btn");
                var alarmSound = document.getElementById("alarm-sound");
                
                // Gerar ticks radiais
                function gerarTicks() {{
                    ticksContainer.innerHTML = "";
                    for (var i = 0; i < 60; i++) {{
                        var tick = document.createElement("div");
                        tick.className = "hud-tick";
                        tick.style.transform = "translate(-50%, -50%) rotate(" + (i * 6) + "deg) translateY(-74px)";
                        ticksContainer.appendChild(tick);
                    }}
                }}
                gerarTicks();
                var ticks = document.querySelectorAll(".hud-tick");
                
                function formatarTempo(segs) {{
                    var min = Math.floor(segs / 60);
                    var seg = segs % 60;
                    return (min < 10 ? "0" : "") + min + " " + (seg < 10 ? "0" : "") + seg;
                }}
                
                function toggleMute() {{
                    somAtivo = !somAtivo;
                    if (somAtivo) {{
                        soundToggleBtn.className = "sound-icon active";
                    }} else {{
                        soundToggleBtn.className = "sound-icon";
                    }}
                }}
                
                function atualizarInterface() {{
                    timerTimeDiv.innerText = formatarTempo(segundosRestantes);
                    
                    var fracaoRestante = segundosRestantes / segundosTotais;
                    var ticksAtivos = Math.round(fracaoRestante * 60);
                    
                    // LEDs radiais
                    for (var i = 0; i < 60; i++) {{
                        if (i < ticksAtivos) {{
                            if (modo === 'foco') {{
                                ticks[i].className = "hud-tick active-foco";
                            }} else {{
                                ticks[i].className = "hud-tick active-pausa";
                            }}
                        }} else {{
                            ticks[i].className = "hud-tick";
                        }}
                    }}
                    
                    // Bateria (Dopamina/Energia)
                    var batteryCharge = document.querySelector(".battery-charge");
                    var batteryWidth = Math.round(fracaoRestante * 100);
                    batteryCharge.style.width = batteryWidth + "%";
                    
                    // Modo e Ciclo
                    if (modo === 'foco') {{
                        timerLabelDiv.innerText = "FOCO";
                        timerLabelDiv.style.color = "#FF9F1C";
                    }} else {{
                        timerLabelDiv.innerText = "PAUSA";
                        timerLabelDiv.style.color = "#06D6A0";
                    }}
                    timerCycleDiv.innerText = "CICLO " + cicloAtual + "/" + totalCiclos;
                }}
                
                function toggleTimer() {{
                    if (rodando) {{
                        clearInterval(timerInterv);
                        rodando = false;
                        btnStart.innerText = "RETOMAR";
                        btnStart.style.background = "rgba(255, 255, 255, 0.04)";
                        btnStart.style.color = "#FF9F1C";
                        btnStart.style.border = "1px solid rgba(255, 159, 28, 0.2)";
                        atualizarInterface();
                    }} else {{
                        rodando = true;
                        btnStart.innerText = "PAUSAR";
                        btnStart.style.background = "linear-gradient(135deg, #FF5A5F 0%, #FF9F1C 100%)";
                        btnStart.style.color = "#FFFFFF";
                        btnStart.style.border = "none";
                        atualizarInterface();
                        
                        timerInterv = setInterval(function() {{
                            segundosRestantes--;
                            timerTimeDiv.innerText = formatarTempo(segundosRestantes);
                            
                            var fracaoRestante = segundosRestantes / segundosTotais;
                            var ticksAtivos = Math.round(fracaoRestante * 60);
                            
                            // LEDs
                            for (var i = 0; i < 60; i++) {{
                                if (i < ticksAtivos) {{
                                    if (modo === 'foco') {{
                                        ticks[i].className = "hud-tick active-foco";
                                    }} else {{
                                        ticks[i].className = "hud-tick active-pausa";
                                    }}
                                }} else {{
                                    ticks[i].className = "hud-tick";
                                }}
                            }}
                            
                            // Bateria
                            var batteryCharge = document.querySelector(".battery-charge");
                            var batteryWidth = Math.round(fracaoRestante * 100);
                            batteryCharge.style.width = batteryWidth + "%";
                            
                            if (segundosRestantes <= 0) {{
                                clearInterval(timerInterv);
                                rodando = false;
                                if (somAtivo) {{
                                    alarmSound.play();
                                }}
                                
                                if (modo === 'foco') {{
                                    if (cicloAtual === totalCiclos) {{
                                        btnStart.innerText = "COMPLETO!";
                                        btnStart.style.background = "#06D6A0";
                                        btnStart.disabled = true;
                                        alert("Todos os ciclos de Pomodoro concluídos com sucesso! Reivindique seus pontos!");
                                    }} else {{
                                        modo = 'pausa';
                                        segundosTotais = minutosPausa * 60;
                                        segundosRestantes = segundosTotais;
                                        alert("Sessão de Foco concluída! Hora de um descanso de " + minutosPausa + " minutos.");
                                        toggleTimer();
                                    }}
                                }} else {{
                                    cicloAtual++;
                                    modo = 'foco';
                                    segundosTotais = minutosFoco * 60;
                                    segundosRestantes = segundosTotais;
                                    alert("Intervalo finalizado! Iniciando Ciclo " + cicloAtual + " de Foco.");
                                    toggleTimer();
                                }}
                            }}
                        }}, 1000);
                    }}
                }}
                
                function resetTimer() {{
                    clearInterval(timerInterv);
                    rodando = false;
                    cicloAtual = 1;
                    modo = 'foco';
                    segundosTotais = minutosFoco * 60;
                    segundosRestantes = segundosTotais;
                    
                    btnStart.innerText = "INICIAR";
                    btnStart.disabled = false;
                    btnStart.style.background = "linear-gradient(135deg, #FF9F1C 0%, #FF5A5F 100%)";
                    btnStart.style.color = "#FFFFFF";
                    btnStart.style.border = "none";
                    
                    atualizarInterface();
                }}
                
                atualizarInterface();
            </script>
            """
            # Concatena os estilos do styles.css na tag de estilo do iframe isolado de forma limpa
            style_tag = "<style>\n" + css_iframe_content + "\nhtml, body { background: transparent !important; background-color: transparent !important; margin: 0 !important; padding: 0 !important; overflow: hidden !important; }\n</style>\n"
            pomo_html_completo = style_tag + pomo_html
            
            st.components.v1.html(pomo_html_completo, height=385)
            
            st.markdown("<p style='text-align:center; color:#8E9AAF; font-size:11px; margin-top:-5px;'>Após o fim das sessões, selecione quantos ciclos concluiu e reivindique seus pontos!</p>", unsafe_allow_html=True)
            
            col_reivindicar_1, col_reivindicar_2 = st.columns([7, 5])
            with col_reivindicar_1:
                ciclos_concluidos = st.number_input("Ciclos concluídos:", min_value=1, max_value=ciclos_planejados, value=ciclos_planejados, step=1, key="ciclos_concluidos_pomo")
            with col_reivindicar_2:
                st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
                pontos_ganhos = ciclos_concluidos * 5
                btn_reivindicar = st.button(f"🏆 Reivindicar +{pontos_ganhos} pts", use_container_width=True)
                
            if btn_reivindicar:
                for _ in range(ciclos_concluidos):
                    db.registrar_sessao_pomodoro(minutos_foco, cat_pomo)
                st.toast(f"Foco Registrado! {ciclos_concluidos} ciclo(s) em {cat_pomo}. +{pontos_ganhos} Pontos!", icon="🏆")
                ativar_confete()
                st.rerun()

