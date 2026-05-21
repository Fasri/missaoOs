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
                        colors: ['#66FCF1', '#8338EC', '#06D6A0', '#FF5A5F']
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

# --- CABEÇALHO PRINCIPAL ---
col_logo, col_desc = st.columns([8, 4])
with col_logo:
    st.markdown("<h1 class='header-titulo'>MISSION OS</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-titulo'>SISTEMA OPERACIONAL TÁTICO DE EXECUÇÃO PESSOAL</p>", unsafe_allow_html=True)
with col_desc:
    hoje_formatado = datetime.now().strftime("%A, %d de %B de %Y").upper()
    st.markdown(f"<div style='text-align: right; color: #8E9AAF; font-weight: 600; padding-top: 15px;'>{hoje_formatado}</div>", unsafe_allow_html=True)

st.markdown("<hr style='border-color: rgba(102, 252, 241, 0.1); margin-top: 0; margin-bottom: 25px;'>", unsafe_allow_html=True)

# --- CRIAÇÃO DE TRÊS COLUNAS TÁTICAS ---
col_stats, col_ops, col_tools = st.columns([3, 5, 4])

# --- COLUNA 1: PERFIL & RANKING OPERACIONAL ---
with col_stats:
    with st.container(border=True):
        st.markdown("<h3 style='margin-top:0; color:#66FCF1; font-weight:600;'>OPERADOR</h3>", unsafe_allow_html=True)
        
        # Obtém dados da pontuação diária e nível do ranking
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
            <div style='margin-bottom: 15px;'>
                <span class='badge-ranking {badge_class}'>{nivel}</span>
            </div>
        """, unsafe_allow_html=True)
        
        # Barra de Progresso do Nível Atual
        st.markdown(f"""
            <div style='margin-bottom: 5px; font-weight: 600; font-size: 14px;'>
                Progresso do Nível ({pontuacao['total']} / {max_pontos} pts)
            </div>
        """, unsafe_allow_html=True)
        st.progress(progresso)
        
        st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 15px 0;'>", unsafe_allow_html=True)
        
        # Detalhamento de Pontos do Dia
        st.markdown("<h5 style='margin-top:0; color:#C5C6C7;'>Distribuição de Dopamina Diária</h5>", unsafe_allow_html=True)
        
        col_pts1, col_pts2 = st.columns(2)
        with col_pts1:
            st.markdown(f"**⚡ Missões:** {pontuacao['missoes_diarias'] + pontuacao['missoes_semanais']} pts")
            st.markdown(f"**🔥 Hábitos:** {pontuacao['habitos']} pts")
        with col_pts2:
            st.markdown(f"**⏱️ Pomodoros:** {pontuacao['pomodoros']} pts")
            st.markdown(f"**🎯 Total:** {pontuacao['total']} pts")
            
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
    
    # Gráfico de Consistência Semanal (Plotly)
    with st.container(border=True):
        st.markdown("<h4 style='margin-top:0; color:#66FCF1; font-weight:600;'>CONSISTÊNCIA OPERACIONAL</h4>", unsafe_allow_html=True)
        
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
                marker_line_color='#8338EC',
                marker_line_width=1.5,
                opacity=0.85,
                hovertemplate="Dia: %{x}<br>Pontos: %{y}"
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=10, r=10, t=10, b=10),
                height=180,
                xaxis=dict(showgrid=False, tickangle=0),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', title="")
            )
            st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        else:
            st.markdown(
                "<p style='color:#8E9AAF; font-style:italic; font-size:13px; text-align:center; padding: 30px 0;'>"
                "Ainda sem operações registradas esta semana. Conclua missões ou hábitos para gerar dados!"
                "</p>",
                unsafe_allow_html=True
            )
            
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
    
    # --- BLOCO DE MÉTRICAS OPERACIONAIS ---
    with st.container(border=True):
        st.markdown("<h4 style='margin-top:0; color:#66FCF1; font-weight:600;'>📈 MÉTRICAS OPERACIONAIS</h4>", unsafe_allow_html=True)
        
        metricas = db.obter_metricas_analiticas()
        
        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-label'>Hábitos</div>
                    <div class='metric-value'>{metricas['taxa_habitos']:.1f}%</div>
                    <div class='metric-target'>🎯 Consistência</div>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-label'>Pomodoros/Dia</div>
                    <div class='metric-value'>{metricas['pomodoros_dia']:.1f}</div>
                    <div class='metric-target'>🎯 Foco</div>
                </div>
            """, unsafe_allow_html=True)
        with col_m2:
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-label'>Streak Média</div>
                    <div class='metric-value'>{metricas['streak_media']:.1f}d</div>
                    <div class='metric-target'>🎯 Disciplina</div>
                </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
                <div class='metric-card'>
                    <div class='metric-label'>Missões Concluídas</div>
                    <div class='metric-value'>{metricas['missoes_concluidas']}</div>
                    <div class='metric-target'>🎯 Execução</div>
                </div>
            """, unsafe_allow_html=True)

# --- COLUNA 2: CENTRO DE OPERAÇÕES (MISSÕES) ---
with col_ops:
    with st.container(border=True):
        # Cabeçalho do Módulo de Missões
        col_tab1, col_tab2 = st.columns([6, 4])
        with col_tab1:
            st.markdown("<h3 style='margin-top:0; color:#66FCF1; font-weight:600;'>CENTRO DE OPERAÇÕES</h3>", unsafe_allow_html=True)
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
            # Loop pelas missões
            for missao in missoes:
                is_concluida = bool(missao["status"])
                card_class = "concluido" if is_concluida else ""
                
                # Colunas para renderizar o cartão de missão de forma elegante
                col_chk, col_info, col_del = st.columns([1, 9, 1])
                
                with col_chk:
                    # Checkbox de conclusão
                    chk_key = f"chk_mis_{missao['id']}"
                    chk_value = st.checkbox("", value=is_concluida, key=chk_key, label_visibility="collapsed")
                    
                    # Se mudou o estado, atualiza banco
                    if chk_value != is_concluida:
                        db.concluir_missao(missao["id"], 1 if chk_value else 0)
                        if chk_value:
                            st.toast(f"Missão Concluída! +{missao['pontos']} Pontos de Dopamina!", icon="🔥")
                            ativar_confete()
                        st.rerun()
                        
                with col_info:
                    # Título riscado se concluído
                    titulo_styled = f"<s>{missao['titulo']}</s>" if is_concluida else missao["titulo"]
                    cor_categoria = "rgba(102, 252, 241, 0.6)" if not is_concluida else "#8E9AAF"
                    
                    tipo_badge = f" | {missao['tipo'].upper()}" if tipo_missao == "Todas" else ""
                    st.markdown(f"""
                        <div style='padding-top: 2px;'>
                            <strong style='font-size: 16px; color: {"#FFFFFF" if not is_concluida else "#8E9AAF"};'>{titulo_styled}</strong><br>
                            <span style='font-size: 12px; color: {cor_categoria}; font-weight:600;'>{missao['categoria']}{tipo_badge}</span>
                            <span style='font-size: 12px; color: {"#8338EC" if not is_concluida else "#8E9AAF"}; font-weight:bold; margin-left: 10px;'>+{missao['pontos']} pts</span>
                        </div>
                    """, unsafe_allow_html=True)
                    
                with col_del:
                    # Botão de excluir missão
                    del_btn = st.button("🗑️", key=f"del_mis_{missao['id']}", help="Excluir missão permanentemente")
                    if del_btn:
                        db.excluir_missao(missao["id"])
                        st.toast("Missão abortada e excluída.", icon="🗑️")
                        st.rerun()
                
                st.markdown("<hr style='border-color: rgba(255,255,255,0.03); margin: 8px 0;'>", unsafe_allow_html=True)

# --- COLUNA 3: HÁBITOS NÃO NEGOCIÁVEIS & TIMER POMODORO ---
with col_tools:
    # --- BLOCO DE HÁBITOS ---
    with st.container(border=True):
        st.markdown("<h3 style='margin-top:0; color:#66FCF1; font-weight:600;'>HÁBITOS NÃO NEGOCIÁVEIS</h3>", unsafe_allow_html=True)
        st.markdown("<p style='color: #8E9AAF; font-size:12px; margin-top:-5px;'>Cálculo de Streak ativo. Cada hábito concluído concede +5 pts diariamente.</p>", unsafe_allow_html=True)
        st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 10px 0 15px 0;'>", unsafe_allow_html=True)
        
        # Carrega hábitos ativos e o status de hoje
        habitos_hoje = db.obter_status_habitos_do_dia()
        
        for habito in habitos_hoje:
            is_concluido = bool(habito["concluido"])
            streak = db.calcular_streak_habito(habito["habito_id"])
            
            col_hab_chk, col_hab_txt, col_hab_str = st.columns([1.5, 7.5, 3])
            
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
                    <div style='padding-top: 4px;'>
                        <strong style='font-size: 15px; color: {"#FFFFFF" if not is_concluido else "#06D6A0"};'>{nome_styled}</strong>
                    </div>
                """, unsafe_allow_html=True)
                
            with col_hab_str:
                streak_color = "#FF9F1C" if streak > 0 else "#8E9AAF"
                st.markdown(f"""
                    <div style='padding-top: 4px; text-align: right;'>
                        <span style='color: {streak_color}; font-weight: bold; font-size: 13px;'>🔥 {streak}d</span>
                    </div>
                """, unsafe_allow_html=True)
                
            st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
            
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
    
    # --- BLOCO TIMER POMODORO (HTML/JS Dopaminérgico e Livre de Latência de Servidor) ---
    with st.container(border=True):
        st.markdown("<h3 style='margin-top:0; color:#FF5A5F; font-weight:600;'>BLOCO DE FOCO (POMODORO)</h3>", unsafe_allow_html=True)
        st.markdown("<p style='color: #8E9AAF; font-size:12px; margin-top:-5px;'>Foco ativo de baixa fricção. Sessão finalizada garante +5 pts.</p>", unsafe_allow_html=True)
        st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 10px 0 15px 0;'>", unsafe_allow_html=True)
        
        # Seletor de Categoria e Tempo no Streamlit para alimentar o Banco de Dados
        col_pomo_cfg1, col_pomo_cfg2 = st.columns(2)
        with col_pomo_cfg1:
            cat_pomo = st.selectbox("Foco em:", ["Estudo 📚", "Engenharia de Dados ⚙️", "Trabalho 🔒", "Escrever Código 💻"])
        with col_pomo_cfg2:
            tempo_selecionado = st.selectbox("Duração (Min)", ["25 minutos (Foco)", "50 minutos (Foco)", "5 minutos (Pausa)", "10 minutos (Pausa)"])
            
        # Extrai o valor numérico de minutos
        minutos_foco = int(tempo_selecionado.split(" ")[0])
        
        # Widget do Timer Pomodoro em HTML/JS injetado.
        som_url = "https://actions.google.com/sounds/v1/alarms/digital_watch_alarm_long.ogg"
        
        pomo_html = f"""
        <div id="pomodoro-app" style="text-align: center; font-family: 'Outfit', sans-serif;">
            <div id="timer-box" style="
                background: radial-gradient(circle, rgba(31,40,51,0.9) 0%, rgba(11,12,16,0.95) 100%);
                border: 3px solid rgba(255, 90, 95, 0.4);
                border-radius: 50%;
                width: 180px;
                height: 180px;
                margin: 10px auto;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                box-shadow: 0 0 20px rgba(255, 90, 95, 0.15);
                transition: all 0.3s ease;
            ">
                <div id="timer-time" style="font-size: 38px; font-weight: 800; color: #FFFFFF; font-family: monospace;">
                    {minutos_foco:02d}:00
                </div>
                <div id="timer-label" style="font-size: 10px; text-transform: uppercase; color: #FF5A5F; font-weight:600; letter-spacing: 1px;">
                    Operação Ativa
                </div>
            </div>
            
            <div style="margin-top: 15px;">
                <button id="btn-start" onclick="toggleTimer()" style="
                    background: linear-gradient(45deg, #FF5A5F, #8338EC);
                    color: white;
                    border: none;
                    padding: 6px 15px;
                    font-size: 12px;
                    font-weight: bold;
                    border-radius: 20px;
                    cursor: pointer;
                    margin-right: 5px;
                    box-shadow: 0 4px 10px rgba(0,0,0,0.3);
                ">INICIAR</button>
                <button id="btn-reset" onclick="resetTimer()" style="
                    background: rgba(255,255,255,0.08);
                    color: #8E9AAF;
                    border: 1px solid rgba(255,255,255,0.1);
                    padding: 5px 12px;
                    font-size: 12px;
                    border-radius: 20px;
                    cursor: pointer;
                ">RESETAR</button>
            </div>
            
            <audio id="alarm-sound" src="{som_url}" preload="auto"></audio>
        </div>
    
        <script>
            var timerInterv;
            var totalSegundos = {minutos_foco} * 60;
            var segundosRestantes = totalSegundos;
            var rodando = false;
            
            var timerTimeDiv = document.getElementById("timer-time");
            var timerBoxDiv = document.getElementById("timer-box");
            var btnStart = document.getElementById("btn-start");
            var alarmSound = document.getElementById("alarm-sound");
            
            function formatarTempo(segs) {{
                var min = Math.floor(segs / 60);
                var seg = segs % 60;
                return (min < 10 ? "0" : "") + min + ":" + (seg < 10 ? "0" : "") + seg;
            }}
            
            function toggleTimer() {{
                if (rodando) {{
                    // Pausar
                    clearInterval(timerInterv);
                    rodando = false;
                    btnStart.innerText = "RETOMAR";
                    btnStart.style.background = "linear-gradient(45deg, #06D6A0, #00B4D8)";
                    timerBoxDiv.style.borderColor = "rgba(255, 90, 95, 0.4)";
                    timerBoxDiv.style.boxShadow = "0 0 20px rgba(255, 90, 95, 0.15)";
                }} else {{
                    // Iniciar
                    rodando = true;
                    btnStart.innerText = "PAUSAR";
                    btnStart.style.background = "linear-gradient(45deg, #FF9F1C, #FF5A5F)";
                    timerBoxDiv.style.borderColor = "rgba(255, 90, 95, 0.8)";
                    timerBoxDiv.style.boxShadow = "0 0 35px rgba(255, 90, 95, 0.35)";
                    
                    timerInterv = setInterval(function() {{
                        segundosRestantes--;
                        timerTimeDiv.innerText = formatarTempo(segundosRestantes);
                        
                        if (segundosRestantes <= 0) {{
                            clearInterval(timerInterv);
                            rodando = false;
                            alarmSound.play();
                            
                            btnStart.innerText = "CONCLUÍDO!";
                            btnStart.style.background = "#06D6A0";
                            btnStart.disabled = true;
                            
                            timerBoxDiv.style.borderColor = "#06D6A0";
                            timerBoxDiv.style.boxShadow = "0 0 35px rgba(6, 214, 160, 0.5)";
                            
                            alert("Sessão de Foco Concluída com Sucesso! Reivindique sua recompensa no MissionOS.");
                        }}
                    }}, 1000);
                }}
            }}
            
            function resetTimer() {{
                clearInterval(timerInterv);
                rodando = false;
                segundosRestantes = totalSegundos;
                timerTimeDiv.innerText = formatarTempo(segundosRestantes);
                btnStart.innerText = "INICIAR";
                btnStart.disabled = false;
                btnStart.style.background = "linear-gradient(45deg, #FF5A5F, #8338EC)";
                timerBoxDiv.style.borderColor = "rgba(255, 90, 95, 0.4)";
                timerBoxDiv.style.boxShadow = "0 0 20px rgba(255, 90, 95, 0.15)";
            }}
        </script>
        """
        st.components.v1.html(pomo_html, height=250)
        
        # Botão de Reivindicação
        st.markdown("<p style='text-align:center; color:#8E9AAF; font-size:11px; margin-top:-5px;'>Após o fim do cronômetro, clique abaixo para registrar os pontos!</p>", unsafe_allow_html=True)
        
        btn_reivindicar = st.button("🏆 Reivindicar +5 Pontos de Foco", use_container_width=True)
        
        if btn_reivindicar:
            db.registrar_sessao_pomodoro(minutos_foco, cat_pomo)
            st.toast(f"Foco Registrado com Sucesso! Categoria: {cat_pomo}. +5 Pontos!", icon="🏆")
            ativar_confete()
            st.rerun()
