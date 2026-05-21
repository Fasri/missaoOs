import sqlite3
from datetime import datetime, date, timedelta

DB_PATH = "mission_os.db"

def obter_conexao():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_banco():
    """Cria as tabelas do banco de dados e insere os hábitos padrão se não existirem."""
    conn = obter_conexao()
    cursor = conn.cursor()

    # Tabela de Missões
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS missoes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        categoria TEXT NOT NULL,
        pontos INTEGER NOT NULL,
        status INTEGER NOT NULL DEFAULT 0,
        tipo TEXT NOT NULL DEFAULT 'diaria', -- 'diaria' ou 'semanal'
        data_criacao DATE NOT NULL,
        data_conclusao TIMESTAMP
    )
    """)

    # Tabela de Hábitos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS habitos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL UNIQUE,
        ativo INTEGER NOT NULL DEFAULT 1,
        data_criacao DATE NOT NULL
    )
    """)

    # Tabela de Histórico de Hábitos
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS historico_habitos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        habito_id INTEGER NOT NULL,
        data DATE NOT NULL,
        concluido INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(habito_id) REFERENCES habitos(id),
        UNIQUE(habito_id, data)
    )
    """)

    # Tabela de Sessões de Pomodoro
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessoes_pomodoro (
        sessao_id INTEGER PRIMARY KEY AUTOINCREMENT,
        duracao INTEGER NOT NULL,
        categoria TEXT NOT NULL,
        data TIMESTAMP NOT NULL
    )
    """)

    conn.commit()

    # Inserção dos hábitos padrão não negociáveis
    habitos_padrao = [
        "Acordar 4h",
        "Exercício físico",
        "Deep Work",
        "Sem redes sociais até 11h",
        "Revisão noturna"
    ]
    
    hoje = date.today().isoformat()
    for habito in habitos_padrao:
        try:
            cursor.execute(
                "INSERT OR IGNORE INTO habitos (nome, ativo, data_criacao) VALUES (?, 1, ?)",
                (habito, hoje)
            )
        except sqlite3.Error:
            pass
            
    conn.commit()
    conn.close()

# --- OPERAÇÕES DE MISSÕES ---

def adicionar_missao(titulo, categoria, pontos, tipo='diaria', data_ref=None):
    if data_ref is None:
        data_ref = date.today().isoformat()
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO missoes (titulo, categoria, pontos, status, tipo, data_criacao) VALUES (?, ?, ?, 0, ?, ?)",
        (titulo, categoria, pontos, tipo, data_ref)
    )
    conn.commit()
    conn.close()

def concluir_missao(missao_id, status=1):
    conn = obter_conexao()
    cursor = conn.cursor()
    data_conclusao = datetime.now().isoformat() if status == 1 else None
    cursor.execute(
        "UPDATE missoes SET status = ?, data_conclusao = ? WHERE id = ?",
        (status, data_conclusao, missao_id)
    )
    conn.commit()
    conn.close()

def excluir_missao(missao_id):
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM missoes WHERE id = ?", (missao_id,))
    conn.commit()
    conn.close()

def obter_missoes_do_dia(data_ref=None):
    if data_ref is None:
        data_ref = date.today().isoformat()
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM missoes WHERE tipo = 'diaria' AND data_criacao = ? ORDER BY id DESC",
        (data_ref,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def obter_missoes_semanais(data_ref=None):
    if data_ref is None:
        data_ref = date.today()
    elif isinstance(data_ref, str):
        data_ref = date.fromisoformat(data_ref)
        
    # Encontra o início da semana (segunda-feira) e fim da semana (domingo)
    inicio_semana = data_ref - timedelta(days=data_ref.weekday())
    fim_semana = inicio_semana + timedelta(days=6)
    
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM missoes WHERE tipo = 'semanal' AND data_criacao BETWEEN ? AND ? ORDER BY id DESC",
        (inicio_semana.isoformat(), fim_semana.isoformat())
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def obter_todas_missoes():
    """Retorna todas as missões cadastradas no sistema, ordenadas pelas pendentes primeiro."""
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM missoes ORDER BY status ASC, id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- OPERAÇÕES DE HÁBITOS ---

def obter_habitos_ativos():
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM habitos WHERE ativo = 1 ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def obter_status_habitos_do_dia(data_ref=None):
    if data_ref is None:
        data_ref = date.today().isoformat()
    conn = obter_conexao()
    cursor = conn.cursor()
    
    # Junta os hábitos ativos com o histórico para a data de referência específica
    cursor.execute("""
        SELECT h.id as habito_id, h.nome, COALESCE(hh.concluido, 0) as concluido
        FROM habitos h
        LEFT JOIN historico_habitos hh ON h.id = hh.habito_id AND hh.data = ?
        WHERE h.ativo = 1
        ORDER BY h.id ASC
    """, (data_ref,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def marcar_habito(habito_id, concluido, data_ref=None):
    if data_ref is None:
        data_ref = date.today().isoformat()
    conn = obter_conexao()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO historico_habitos (habito_id, data, concluido)
        VALUES (?, ?, ?)
        ON CONFLICT(habito_id, data) DO UPDATE SET concluido = excluded.concluido
    """, (habito_id, data_ref, 1 if concluido else 0))
    
    conn.commit()
    conn.close()

def calcular_streak_habito(habito_id, data_ref=None):
    """Calcula o streak atual (dias consecutivos) de um hábito."""
    if data_ref is None:
        data_ref = date.today()
    elif isinstance(data_ref, str):
        data_ref = date.fromisoformat(data_ref)
        
    conn = obter_conexao()
    cursor = conn.cursor()
    
    # Busca o histórico do hábito ordenado por data descendente
    cursor.execute("""
        SELECT data, concluido FROM historico_habitos 
        WHERE habito_id = ? AND data <= ?
        ORDER BY data DESC
    """, (habito_id, data_ref.isoformat()))
    
    historico = cursor.fetchall()
    conn.close()
    
    if not historico:
        return 0
        
    streaks = 0
    data_esperada = data_ref
    
    # Se o primeiro registro não é de hoje, mas é de ontem, e hoje ainda não está concluído,
    # permitimos que o streak continue ativo com base no dia de ontem (para não quebrar enquanto hoje está rodando).
    primeiro_registro_data = date.fromisoformat(historico[0]['data'])
    
    if primeiro_registro_data == data_ref:
        if historico[0]['concluido'] == 1:
            streaks += 1
            data_esperada = data_ref - timedelta(days=1)
            index_inicio = 1
        else:
            # Hoje foi marcado como não concluído. Verificamos ontem.
            data_esperada = data_ref - timedelta(days=1)
            index_inicio = 1
    elif primeiro_registro_data == data_ref - timedelta(days=1):
        # Hoje ainda não foi marcado (ou não existe histórico de hoje), começamos a olhar de ontem
        data_esperada = data_ref - timedelta(days=1)
        index_inicio = 0
    else:
        # O último registro é mais antigo que ontem, ou seja, quebrou o streak
        return 0

    for i in range(index_inicio, len(historico)):
        item_data = date.fromisoformat(historico[i]['data'])
        concluido = historico[i]['concluido']
        
        if item_data == data_esperada:
            if concluido == 1:
                streaks += 1
                data_esperada -= timedelta(days=1)
            else:
                break
        elif item_data < data_esperada:
            # Houve um pulo nas datas (dias sem marcação), o que significa que falhou/resetou
            break
            
    return streaks

# --- OPERAÇÕES DE POMODORO ---

def registrar_sessao_pomodoro(duracao, categoria):
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO sessoes_pomodoro (duracao, categoria, data) VALUES (?, ?, ?)",
        (duracao, categoria, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def obter_sessoes_pomodoro_do_dia(data_ref=None):
    if data_ref is None:
        data_ref = date.today().isoformat()
    conn = obter_conexao()
    cursor = conn.cursor()
    # Filtra por sessões na data atual
    cursor.execute(
        "SELECT * FROM sessoes_pomodoro WHERE strftime('%Y-%m-%d', data) = ? ORDER BY data DESC",
        (data_ref,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

# --- GAMIFICAÇÃO & PONTUAÇÃO ---

def obter_pontuacao_diaria(data_ref=None):
    if data_ref is None:
        data_ref = date.today().isoformat()
        
    conn = obter_conexao()
    cursor = conn.cursor()
    
    # 1. Pontuação das Missões diárias concluídas hoje
    cursor.execute(
        "SELECT SUM(pontos) as total FROM missoes WHERE status = 1 AND data_criacao = ? AND tipo = 'diaria'",
        (data_ref,)
    )
    pontos_missoes_diarias = cursor.fetchone()['total'] or 0
    
    # 2. Pontuação das Missões semanais concluídas hoje
    # Filtramos as missões semanais que foram concluídas na data_ref (usando o campo data_conclusao)
    cursor.execute(
        "SELECT SUM(pontos) as total FROM missoes WHERE status = 1 AND strftime('%Y-%m-%d', data_conclusao) = ? AND tipo = 'semanal'",
        (data_ref,)
    )
    pontos_missoes_semanais = cursor.fetchone()['total'] or 0
    
    # 3. Pontuação de Hábitos (5 pontos por hábito concluído)
    cursor.execute(
        "SELECT COUNT(*) as total FROM historico_habitos WHERE concluido = 1 AND data = ?",
        (data_ref,)
    )
    habitos_concluidos = cursor.fetchone()['total'] or 0
    pontos_habitos = habitos_concluidos * 5
    
    # 4. Pontuação de Pomodoros (5 pontos extras por sessão de Pomodoro concluída hoje)
    cursor.execute(
        "SELECT COUNT(*) as total FROM sessoes_pomodoro WHERE strftime('%Y-%m-%d', data) = ?",
        (data_ref,)
    )
    pomodoros_concluidos = cursor.fetchone()['total'] or 0
    pontos_pomodoros = pomodoros_concluidos * 5
    
    total_pontos = pontos_missoes_diarias + pontos_missoes_semanais + pontos_habitos + pontos_pomodoros
    conn.close()
    
    return {
        "total": total_pontos,
        "missoes_diarias": pontos_missoes_diarias,
        "missoes_semanais": pontos_missoes_semanais,
        "habitos": pontos_habitos,
        "pomodoros": pontos_pomodoros
    }

def calcular_nivel(pontos):
    if pontos <= 20:
        return "Sobrevivência 💀", pontos / 20.0, 20
    elif pontos <= 40:
        return "Soldado 🪖", (pontos - 20) / 20.0, 40
    elif pontos <= 60:
        return "Operador ⚙️", (pontos - 40) / 20.0, 60
    elif pontos <= 80:
        return "Elite ⚡", (pontos - 60) / 20.0, 80
    else:
        # A partir de 80 pontos é Operação Brutal. Progresso 100%
        return "Operação Brutal 🔥", 1.0, 100

# --- ESTATÍSTICAS PARA PLOTLY ---

def obter_historico_pontuacao_ultimos_dias(dias=7):
    hoje = date.today()
    historico = []
    
    for i in range(dias - 1, -1, -1):
        dia_analise = hoje - timedelta(days=i)
        data_str = dia_analise.isoformat()
        pontos_info = obter_pontuacao_diaria(data_str)
        historico.append({
            "data": dia_analise.strftime("%d/%m"),
            "pontos": pontos_info["total"],
            "missoes": pontos_info["missoes_diarias"] + pontos_info["missoes_semanais"],
            "habitos": pontos_info["habitos"],
            "pomodoros": pontos_info["pomodoros"]
        })
    return historico

def obter_distribuicao_categorias_pomodoro():
    conn = obter_conexao()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT categoria, SUM(duracao) as minutos, COUNT(*) as sessoes 
        FROM sessoes_pomodoro 
        GROUP BY categoria
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def obter_metricas_analiticas(dias=7):
    """Calcula as quatro métricas operacionais para o painel de produtividade."""
    conn = obter_conexao()
    cursor = conn.cursor()
    hoje = date.today()
    data_limite = hoje - timedelta(days=dias - 1)
    data_limite_str = data_limite.isoformat()
    
    # 1. Taxa de Conclusão de Hábitos
    cursor.execute("SELECT id FROM habitos WHERE ativo = 1")
    habitos_ativos = [r['id'] for r in cursor.fetchall()]
    total_habitos_ativos = len(habitos_ativos)
    
    if total_habitos_ativos > 0:
        total_oportunidades = total_habitos_ativos * dias
        placeholders = ','.join(['?'] * len(habitos_ativos))
        cursor.execute(f"""
            SELECT COUNT(*) as concluidos FROM historico_habitos 
            WHERE habito_id IN ({placeholders}) AND concluido = 1 AND data BETWEEN ? AND ?
        """, (*habitos_ativos, data_limite_str, hoje.isoformat()))
        total_concluidos = cursor.fetchone()['concluidos'] or 0
        taxa_habitos = (total_concluidos / total_oportunidades * 100)
    else:
        taxa_habitos = 0.0
    
    # 2. Streak Média
    if total_habitos_ativos > 0:
        streaks = [calcular_streak_habito(h_id) for h_id in habitos_ativos]
        streak_media = sum(streaks) / len(streaks)
    else:
        streak_media = 0.0
        
    # 3. Média de Pomodoros por Dia
    cursor.execute("""
        SELECT COUNT(*) as total FROM sessoes_pomodoro 
        WHERE strftime('%Y-%m-%d', data) BETWEEN ? AND ?
    """, (data_limite_str, hoje.isoformat()))
    total_pomodoros = cursor.fetchone()['total'] or 0
    pomodoros_dia = total_pomodoros / dias
    
    # 4. Missões Concluídas (Histórico Total Acumulado)
    cursor.execute("SELECT COUNT(*) as total FROM missoes WHERE status = 1")
    missoes_concluidas = cursor.fetchone()['total'] or 0
    
    conn.close()
    return {
        "taxa_habitos": taxa_habitos,
        "streak_media": streak_media,
        "pomodoros_dia": pomodoros_dia,
        "missoes_concluidas": missoes_concluidas
    }

