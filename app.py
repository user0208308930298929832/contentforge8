
import streamlit as st
import pandas as pd
from datetime import datetime, date, time, timedelta
import uuid, random, json

st.set_page_config(page_title="ContentForge 8.0 • Smart Weekly Planner", layout="wide")

# ---------------- State ----------------
def sget(k, default):
    if k not in st.session_state: st.session_state[k] = default
    return st.session_state[k]

user = sget("user", {
    "brand":"Minha Marca",
    "niche":"Negócio digital",
    "tone":"profissional",
    "plan":"Starter",
    "today_generations":0,
    "month_generations":0,
    "text_credits":9999,
})

planner = sget("planner", [])
done = sget("done", [])
week_offset = sget("week_offset", 0)
selected_ev = sget("selected_ev", None)

# ---------------- Plans ----------------
PLANS = {
    "Starter": {"gen_per_day": 5, "performance": False, "export": True},
    "Pro":     {"gen_per_day": 25, "performance": True,  "export": True},
    "Pro+":    {"gen_per_day": 999999, "performance": True, "export": True},
}

def can_generate_today():
    lim = PLANS[user["plan"]]["gen_per_day"]
    return user["today_generations"] < lim

def register_generation(n=1):
    user["today_generations"] += n
    user["month_generations"] += n

def unique_id():
    return uuid.uuid4().hex[:12]

# ---------------- Theme (neutral) ----------------
BASE_CSS = """
<style>
.block-container {padding-top: 1rem; padding-bottom: 2rem;}
.card {background:#ffffff; border:1px solid #e8e8e8; border-radius:14px; padding:16px;}
.kpi {display:grid; grid-template-columns:repeat(3,1fr); gap:10px;}
.kpi > div {background:#fafafa; border:1px solid #ececec; border-radius:10px; padding:12px; text-align:center;}
.grid7 {display:grid; grid-template-columns:repeat(7,1fr); gap:10px;}
.day {background:#ffffff; border:1px solid #e8e8e8; border-radius:12px; padding:10px; min-height:180px;}
.day h4 {margin:.2rem 0 .6rem 0; font-size:.95rem}
.reco {display:inline-block; background:#ffed9e; color:#111; font-weight:600; padding:2px 8px; border-radius:999px; border:1px solid #e6d370; font-size:.8rem}
</style>
"""
st.markdown(BASE_CSS, unsafe_allow_html=True)

# ---------------- Sidebar ----------------
st.sidebar.header("Plano & Perfil")
user["plan"] = st.sidebar.selectbox("Plano", list(PLANS.keys()), index=list(PLANS.keys()).index(user["plan"]))
st.sidebar.caption(f"Gerações hoje: {user['today_generations']}/{PLANS[user['plan']]['gen_per_day']}")
st.sidebar.caption(f"Mês: {user['month_generations']}")
user["brand"] = st.sidebar.text_input("Marca", user["brand"])
user["niche"] = st.sidebar.text_input("Nicho/tema", user["niche"])
user["tone"]  = st.sidebar.selectbox("Tom", ["profissional","casual","premium","urgente"], index=["profissional","casual","premium","urgente"].index(user["tone"]))

st.title("ContentForge 8.0 • Smart Weekly Planner")
st.caption("Gera conteúdo inteligente • Agenda numa vista semanal horizontal • Marca como concluído e exporta")

tab_gen, tab_plan, tab_perf, tab_exp = st.tabs(["✨ Gerar", "📅 Planner", "📈 Performance", "📤 Export"])

# ---------------- Helper: Week dates ----------------
def monday_of_week(offset_weeks:int=0) -> date:
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return monday + timedelta(days=7*offset_weeks)

def week_days(offset_weeks:int=0):
    m = monday_of_week(offset_weeks)
    return [m + timedelta(days=i) for i in range(7)]

# ---------------- Generator (creative v3) ----------------
B2B_TRIGGERS = {"fornecedor","revenda","b2b","wholesale","contacto","venda de contactos"}

def is_b2b(niche:str, brief:str):
    s = (niche + " " + (brief or "")).lower()
    return any(w in s for w in B2B_TRIGGERS)

def make_variations(brand, niche, tone, brief, k=3):
    out = []
    for i in range(k):
        if is_b2b(niche, brief or ""):
            heads = [
                f"Contacto direto garantido — {brand}",
                "Fornecedor verificado, acesso imediato",
                "Reduz custos e ganha velocidade"
            ]
            ctas = ["Garante já o teu contacto.", "Válido hoje — aproveita.", "Fala connosco e ativa já."]
            body = brief or f"Acesso ao fornecedor certo no nicho de {niche}."
            title = heads[i % len(heads)]
            caption = f"{body} {random.choice(ctas)}"
            tags = ["#b2b","#fornecedores","#negocios","#revenda","#contactos","#tshirtsfutebol"]
        else:
            hooks = {
                "profissional": ["O essencial funciona sempre.","Clareza sem ruído.","Qualidade acima de tudo."],
                "casual": ["Sem rodeios — direto ao ponto.","Mais real, menos perfeição.","Bora tornar isto simples."],
                "premium": ["Detalhes que elevam o look.","Elegância é eliminar o excesso.","Feito para durar."],
                "urgente": ["Só hoje.","Últimas unidades.","Aproveita antes que acabe."]
            }
            hook = random.choice(hooks.get(tone, hooks["profissional"]))
            title = f"{brand}: {niche} em foco"
            body = brief or f"O lado real de {brand} no nicho de {niche}."
            caption = f"{hook} {body}"
            tags = ["#inspiracao","#tendencias","#conteudo","#marketing","#pt"]
        vir = round(6.5 + random.uniform(-0.5,1.2), 2)
        fit = round(6.8 + random.uniform(-0.3,0.9), 2)
        score = round(vir*0.6 + fit*0.4, 2)
        out.append({
            "id": uuid.uuid4().hex[:12],
            "title": title[:80],
            "caption": caption[:600],
            "hashtags": tags[:12],
            "score": score,
            "virality": vir,
            "brandfit": fit,
            "platform": random.choice(["instagram","tiktok"]),
        })
    best = max(out, key=lambda x: x["score"])
    best["recommended"] = True
    return out

# ---------------- TAB: Generate ----------------
with tab_gen:
    st.markdown("#### ⚡ Geração inteligente")
    colA,colB = st.columns([2,1])
    with colA:
        brief = st.text_input("O que queres comunicar hoje?", placeholder="Ex.: Desconto de 9,99€ no contacto do fornecedor...")
        extra  = st.text_area("Informação extra (opcional)", placeholder="Público, oferta, objecção...")
    with colB:
        st.write(" ")
        limit_info = f"{user['today_generations']}/{PLANS[user['plan']]['gen_per_day']}"
        st.caption(f"Gerações hoje: **{limit_info}**")
        gen_btn = st.button("⚡ Gerar agora", type="primary", disabled=(not can_generate_today()))

    if gen_btn and can_generate_today():
        st.session_state["generated"] = make_variations(user["brand"], user["niche"], user["tone"], brief or extra, k=3)
        register_generation()
        st.success("Conteúdo gerado com sucesso.")
        st.rerun()

    generated = st.session_state.get("generated", [])
    if generated:
        cols = st.columns(3)
        for i,post in enumerate(generated):
            with cols[i%3]:
                st.markdown(f"**{post['title']}**")
                if post.get("recommended"):
                    st.markdown("<span class='reco'>🌟 Nossa recomendação</span>", unsafe_allow_html=True)
                st.caption(f"Plataforma: {post['platform']} · Score: {post['score']}")
                st.write(post["caption"])
                st.caption("Hashtags: " + " ".join([f"`{t}`" for t in post["hashtags"][:5]]) + (" …" if len(post["hashtags"])>5 else ""))
                c1,c2 = st.columns(2)
                with c1:
                    d = st.date_input("Dia", value=date.today(), key=f"g_d_{post['id']}")
                with c2:
                    hh = st.time_input("Hora", value=time(18,0), key=f"g_t_{post['id']}")
                if st.button("➕ Adicionar ao planner", key=f"add_{post['id']}"):
                    st.session_state["planner"].append({
                        "id": post["id"],
                        "title": post["title"],
                        "caption": post["caption"],
                        "hashtags": post["hashtags"],
                        "platform": post["platform"],
                        "day": d.strftime("%Y-%m-%d"),
                        "time": hh.strftime("%H:%M"),
                        "score": post["score"],
                        "virality": post["virality"],
                        "brandfit": post["brandfit"],
                    })
                    st.success("Adicionado ao planner.")
                    st.rerun()

# ---------------- TAB: Planner (horizontal) ----------------
with tab_plan:
    st.markdown("#### 🗓️ Planner semanal (horizontal)")
    c1,c2,c3 = st.columns([1,1,5])
    with c1:
        if st.button("« Semana anterior"):
            st.session_state["week_offset"] -= 1
            st.rerun()
    with c2:
        if st.button("Próxima semana »"):
            st.session_state["week_offset"] += 1
            st.rerun()
    start = (date.today() - timedelta(days=date.today().weekday())) + timedelta(days=7*st.session_state["week_offset"])
    end = start + timedelta(days=6)
    st.caption(f"De **{start.strftime('%d/%m')}** a **{end.strftime('%d/%m')}**")

    days = [start + timedelta(days=i) for i in range(7)]
    by_day = {d.strftime("%Y-%m-%d"): [] for d in days}
    for ev in planner:
        if ev["day"] in by_day: by_day[ev["day"]].append(ev)
    for k in by_day: by_day[k].sort(key=lambda x: x["time"])

    st.markdown('<div class="grid7">', unsafe_allow_html=True)
    for d in days:
        day_iso = d.strftime("%Y-%m-%d")
        st.markdown("<div class='day'>", unsafe_allow_html=True)
        st.markdown(f"<h4>{d.strftime('%a %d/%m')}</h4>", unsafe_allow_html=True)
        todays = by_day.get(day_iso, [])
        if todays:
            for ev in todays:
                label = f"🕒 {ev['time']} · {ev['platform']} · {ev['title'][:18]}"
                if st.button(label, key=f"open_{ev['id']}", use_container_width=True):
                    st.session_state["selected_ev"] = ev
                    st.rerun()
        else:
            st.caption("—")
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    sel = st.session_state.get("selected_ev")
    if sel:
        st.markdown("---")
        st.markdown(f"### ✨ {sel['title']}")
        cols = st.columns(3)
        cols[0].write(f"**Plataforma:** {sel['platform']}")
        cols[1].write(f"**Dia:** {sel['day']}")
        cols[2].write(f"**Hora:** {sel['time']}")
        st.write("**Legenda**")
        st.write(sel["caption"])
        if sel.get("hashtags"): st.code(" ".join(sel["hashtags"]))
        a,b,c = st.columns(3)
        with a:
            if st.button("✅ Concluído", key=f"done_{sel['id']}"):
                st.session_state["done"].append({**sel, "completed_at": datetime.utcnow().isoformat()})
                st.session_state["planner"] = [e for e in st.session_state["planner"] if e["id"] != sel["id"]]
                st.session_state["selected_ev"] = None
                st.success("Movido para concluídos.")
                st.rerun()
        with b:
            if st.button("🗑️ Remover", key=f"rm_{sel['id']}"):
                st.session_state["planner"] = [e for e in st.session_state["planner"] if e["id"] != sel["id"]]
                st.session_state["selected_ev"] = None
                st.warning("Removido.")
                st.rerun()
        with c:
            if st.button("Fechar detalhe", key=f"close_{sel['id']}"):
                st.session_state["selected_ev"] = None
                st.rerun()

# ---------------- TAB: Performance ----------------
with tab_perf:
    if not PLANS[user["plan"]]["performance"]:
        st.warning("🔒 Performance disponível no plano Pro ou Pro+.")
    else:
        st.markdown("#### 📈 Resultados (concluídos)")
        if not done:
            st.info("Ainda não há publicações concluídas.")
        else:
            df = pd.DataFrame([{
                "dia": e["day"], "hora": e["time"], "plataforma": e["platform"],
                "título": e["title"], "score": e.get("score",7.0), "virality": e.get("virality",7.0)
            } for e in done]).sort_values(["dia","hora"])
            st.dataframe(df, use_container_width=True, hide_index=True)

# ---------------- TAB: Export ----------------
with tab_exp:
    st.markdown("#### ⤵️ Exportar JSON")
    data = {"planner": planner, "done": done}
    payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    st.download_button("Download planner.json", data=payload, file_name="planner.json", mime="application/json")
