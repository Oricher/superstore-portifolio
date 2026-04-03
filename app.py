import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Superstore Analytics",
    page_icon="🏬",
    layout="wide",
)

# ── Data loading & processing ─────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("data/raw/Superstore.csv", encoding="latin-1")
    df["Order Date"] = pd.to_datetime(df["Order Date"], dayfirst=True)
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], dayfirst=True)
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["Month_Name"] = df["Order Date"].dt.strftime("%b")
    df["Quarter"] = df["Order Date"].dt.quarter.map({1: "Q1", 2: "Q2", 3: "Q3", 4: "Q4"})
    df["Days_to_Ship"] = (df["Ship Date"] - df["Order Date"]).dt.days
    df["COGS"] = df["Sales"] - df["Profit"]
    df["Profit_Margin"] = df["Profit"] / df["Sales"] * 100
    return df


df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.title("Filtros")

years = sorted(df["Year"].unique())
sel_years = st.sidebar.multiselect("Ano", years, default=years)

regions = sorted(df["Region"].unique())
sel_regions = st.sidebar.multiselect("Região", regions, default=regions)

segments = sorted(df["Segment"].unique())
sel_segments = st.sidebar.multiselect("Segmento", segments, default=segments)

categories = sorted(df["Category"].unique())
sel_categories = st.sidebar.multiselect("Categoria", categories, default=categories)

mask = (
    df["Year"].isin(sel_years)
    & df["Region"].isin(sel_regions)
    & df["Segment"].isin(sel_segments)
    & df["Category"].isin(sel_categories)
)
fdf = df[mask].copy()

# ── Header ───────────────────────────────────────────────────────────────────
st.title("🏬 Superstore Analytics Dashboard")
st.caption(f"{len(fdf):,} transações · {fdf['Order ID'].nunique():,} pedidos · {fdf['Customer ID'].nunique():,} clientes")

# ── KPI row ───────────────────────────────────────────────────────────────────
total_sales = fdf["Sales"].sum()
total_profit = fdf["Profit"].sum()
profit_margin = total_profit / total_sales * 100 if total_sales else 0
avg_ticket = total_sales / fdf["Order ID"].nunique() if fdf["Order ID"].nunique() else 0
avg_days = fdf["Days_to_Ship"].mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Receita Total", f"${total_sales:,.0f}")
k2.metric("Lucro Total", f"${total_profit:,.0f}")
k3.metric("Margem de Lucro", f"{profit_margin:.1f}%")
k4.metric("Ticket Médio", f"${avg_ticket:,.0f}")
k5.metric("Dias Médios de Envio", f"{avg_days:.1f}")

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📅 Análise Temporal",
    "🗺️ Análise Regional",
    "👥 Segmentos",
    "📦 Produtos & Categorias",
    "🔴 Análise de Perdas",
    "🚚 Logística",
])

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — Análise Temporal
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Evolução de Vendas e Lucro")

    monthly = (
        fdf.groupby(["Year", "Month"])[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    monthly["Period"] = monthly["Year"].astype(str) + "-" + monthly["Month"].astype(str).str.zfill(2)

    fig_time = make_subplots(specs=[[{"secondary_y": True}]])
    fig_time.add_trace(
        go.Scatter(x=monthly["Period"], y=monthly["Sales"], name="Vendas",
                   line=dict(color="#4C78A8"), mode="lines+markers"),
        secondary_y=False,
    )
    fig_time.add_trace(
        go.Scatter(x=monthly["Period"], y=monthly["Profit"], name="Lucro",
                   line=dict(color="#54A24B"), mode="lines+markers"),
        secondary_y=True,
    )
    fig_time.update_layout(title="Vendas e Lucro Mensais", xaxis_title="Período",
                           legend=dict(orientation="h"), height=400)
    fig_time.update_yaxes(title_text="Vendas ($)", secondary_y=False)
    fig_time.update_yaxes(title_text="Lucro ($)", secondary_y=True)
    st.plotly_chart(fig_time, use_container_width=True)

    col_q, col_y = st.columns(2)

    with col_q:
        quarterly = fdf.groupby(["Year", "Quarter"])[["Sales", "Profit"]].sum().reset_index()
        quarterly["Label"] = quarterly["Year"].astype(str) + " " + quarterly["Quarter"]
        fig_q = px.bar(quarterly, x="Label", y="Sales", color="Quarter",
                       title="Vendas por Trimestre", text_auto=".2s")
        fig_q.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig_q, use_container_width=True)

    with col_y:
        yearly = fdf.groupby("Year")[["Sales", "Profit"]].sum().reset_index()
        fig_y = px.bar(yearly, x="Year", y=["Sales", "Profit"],
                       title="Receita vs Lucro por Ano", barmode="group",
                       color_discrete_map={"Sales": "#4C78A8", "Profit": "#54A24B"})
        fig_y.update_layout(height=350, legend_title_text="")
        st.plotly_chart(fig_y, use_container_width=True)

    st.subheader("Sazonalidade Mensal")
    season = (
        fdf.groupby("Month")[["Sales", "Profit"]].mean().reset_index()
    )
    month_labels = {1:"Jan",2:"Fev",3:"Mar",4:"Abr",5:"Mai",6:"Jun",
                    7:"Jul",8:"Ago",9:"Set",10:"Out",11:"Nov",12:"Dez"}
    season["Month_Name"] = season["Month"].map(month_labels)
    fig_season = px.line(season, x="Month_Name", y=["Sales", "Profit"],
                         title="Média Mensal (sazonalidade)",
                         markers=True,
                         color_discrete_map={"Sales": "#4C78A8", "Profit": "#54A24B"})
    fig_season.update_layout(legend_title_text="", height=350)
    st.plotly_chart(fig_season, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 — Análise Regional
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Distribuição por Região")

    regional = fdf.groupby("Region")[["Sales", "Profit"]].sum().reset_index()
    regional["Profit_Margin"] = regional["Profit"] / regional["Sales"] * 100

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        fig_pie = px.pie(regional, names="Region", values="Sales",
                         title="Participação nas Vendas por Região",
                         color_discrete_sequence=px.colors.qualitative.Set2)
        fig_pie.update_traces(textinfo="label+percent")
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_r2:
        fig_rbar = px.bar(regional.sort_values("Profit"), x="Profit", y="Region",
                          orientation="h", color="Profit",
                          color_continuous_scale=["#d62728", "#aec7e8", "#54A24B"],
                          title="Lucro por Região")
        fig_rbar.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_rbar, use_container_width=True)

    st.subheader("Margem de Lucro por Região")
    fig_margin_r = px.bar(regional.sort_values("Profit_Margin"),
                           x="Profit_Margin", y="Region", orientation="h",
                           text=regional.sort_values("Profit_Margin")["Profit_Margin"].map("{:.1f}%".format),
                           title="Margem de Lucro % por Região",
                           color="Profit_Margin",
                           color_continuous_scale=["#d62728", "#fecc5c", "#54A24B"])
    fig_margin_r.update_layout(coloraxis_showscale=False, height=300)
    st.plotly_chart(fig_margin_r, use_container_width=True)

    st.subheader("Top 10 Estados por Lucro")
    state_df = fdf.groupby("State")[["Sales", "Profit"]].sum().reset_index()
    state_df["Profit_Margin"] = state_df["Profit"] / state_df["Sales"] * 100
    top_states = state_df.nlargest(10, "Profit")
    fig_states = px.bar(top_states, x="State", y="Profit",
                         color="Profit_Margin",
                         color_continuous_scale="RdYlGn",
                         title="Top 10 Estados — Lucro (cor = margem %)",
                         text_auto=".2s")
    fig_states.update_layout(height=400)
    st.plotly_chart(fig_states, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 3 — Segmentos
# ════════════════════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("Performance por Segmento de Cliente")

    seg = fdf.groupby("Segment").agg(
        Vendas=("Sales", "sum"),
        Lucro=("Profit", "sum"),
        Pedidos=("Order ID", "nunique"),
        Clientes=("Customer ID", "nunique"),
    ).reset_index()
    seg["Margem"] = seg["Lucro"] / seg["Vendas"] * 100
    seg["Lucro_por_Pedido"] = seg["Lucro"] / seg["Pedidos"]

    col_s1, col_s2, col_s3 = st.columns(3)
    for col, row in zip([col_s1, col_s2, col_s3], seg.itertuples()):
        col.metric(row.Segment, f"${row.Lucro:,.0f}", f"Margem {row.Margem:.1f}%")

    col_sa, col_sb = st.columns(2)
    with col_sa:
        fig_seg_s = px.bar(seg, x="Segment", y="Vendas",
                            color="Segment", text_auto=".2s",
                            title="Vendas por Segmento",
                            color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_seg_s.update_layout(showlegend=False)
        st.plotly_chart(fig_seg_s, use_container_width=True)

    with col_sb:
        fig_seg_p = px.bar(seg, x="Segment", y="Lucro",
                            color="Segment", text_auto=".2s",
                            title="Lucro por Segmento",
                            color_discrete_sequence=px.colors.qualitative.Safe)
        fig_seg_p.update_layout(showlegend=False)
        st.plotly_chart(fig_seg_p, use_container_width=True)

    col_sc, col_sd = st.columns(2)
    with col_sc:
        fig_seg_m = px.bar(seg, x="Segment", y="Margem",
                            color="Margem", text=seg["Margem"].map("{:.1f}%".format),
                            title="Margem de Lucro % por Segmento",
                            color_continuous_scale="RdYlGn")
        fig_seg_m.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_seg_m, use_container_width=True)

    with col_sd:
        fig_seg_lpp = px.bar(seg, x="Segment", y="Lucro_por_Pedido",
                              text_auto=".2f",
                              title="Lucro Médio por Pedido",
                              color="Segment",
                              color_discrete_sequence=px.colors.qualitative.Bold)
        fig_seg_lpp.update_layout(showlegend=False)
        st.plotly_chart(fig_seg_lpp, use_container_width=True)

    st.subheader("Top 10 Clientes mais Rentáveis")
    top_customers = (
        fdf.groupby("Customer Name")[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .nlargest(10, "Profit")
    )
    top_customers["Margem"] = top_customers["Profit"] / top_customers["Sales"] * 100
    fig_tc = px.bar(top_customers, x="Customer Name", y="Profit",
                     color="Margem", text_auto=".2s",
                     title="Top 10 Clientes — Lucro",
                     color_continuous_scale="RdYlGn")
    fig_tc.update_layout(height=400)
    st.plotly_chart(fig_tc, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 4 — Produtos & Categorias
# ════════════════════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("Lucratividade por Categoria e Sub-Categoria")

    cat = fdf.groupby("Category")[["Sales", "Profit"]].sum().reset_index()
    cat["Margem"] = cat["Profit"] / cat["Sales"] * 100

    col_c1, col_c2 = st.columns(2)
    with col_c1:
        fig_cat = px.bar(cat, x="Category", y=["Sales", "Profit"],
                          barmode="group", title="Vendas vs Lucro por Categoria",
                          color_discrete_map={"Sales": "#4C78A8", "Profit": "#54A24B"},
                          text_auto=".2s")
        fig_cat.update_layout(legend_title_text="")
        st.plotly_chart(fig_cat, use_container_width=True)

    with col_c2:
        fig_cat_m = px.bar(cat, x="Category", y="Margem",
                            text=cat["Margem"].map("{:.1f}%".format),
                            color="Margem", color_continuous_scale="RdYlGn",
                            title="Margem de Lucro % por Categoria")
        fig_cat_m.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_cat_m, use_container_width=True)

    subcat = (
        fdf.groupby(["Category", "Sub-Category"])[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .sort_values("Profit")
    )
    subcat["Margem"] = subcat["Profit"] / subcat["Sales"] * 100
    subcat["Color"] = subcat["Profit"].apply(lambda x: "Negativo" if x < 0 else "Positivo")

    fig_subcat = px.bar(
        subcat, x="Profit", y="Sub-Category", orientation="h",
        color="Profit", color_continuous_scale=["#d62728", "#fecc5c", "#54A24B"],
        title="Lucro por Sub-Categoria (vermelho = prejuízo)",
        text=subcat["Profit"].map("${:,.0f}".format),
    )
    fig_subcat.update_layout(coloraxis_showscale=False, height=500)
    st.plotly_chart(fig_subcat, use_container_width=True)

    st.subheader("Top 10 Produtos mais Rentáveis")
    top_prod = (
        fdf.groupby("Product Name")[["Sales", "Profit"]]
        .sum()
        .reset_index()
        .nlargest(10, "Profit")
    )
    fig_tp = px.bar(top_prod, x="Profit", y="Product Name", orientation="h",
                     color="Profit", color_continuous_scale="Blues",
                     title="Top 10 Produtos — Lucro", text_auto=".2s")
    fig_tp.update_layout(coloraxis_showscale=False, height=400)
    st.plotly_chart(fig_tp, use_container_width=True)

    st.subheader("Impacto do Desconto na Margem")
    disc_bins = pd.cut(fdf["Discount"], bins=[0, 0.0001, 0.1, 0.2, 0.3, 0.4, 0.5, 1.0],
                        labels=["0%", "0-10%", "10-20%", "20-30%", "30-40%", "40-50%", ">50%"],
                        include_lowest=True)
    disc_df = fdf.copy()
    disc_df["Discount_Bin"] = disc_bins
    disc_agg = disc_df.groupby("Discount_Bin", observed=True)[["Profit", "Sales"]].mean().reset_index()
    disc_agg["Margem"] = disc_agg["Profit"] / disc_agg["Sales"] * 100

    fig_disc = px.bar(disc_agg, x="Discount_Bin", y="Margem",
                       color="Margem", color_continuous_scale=["#d62728", "#fecc5c", "#54A24B"],
                       text=disc_agg["Margem"].map("{:.1f}%".format),
                       title="Margem Média por Faixa de Desconto")
    fig_disc.update_layout(coloraxis_showscale=False, height=350)
    st.plotly_chart(fig_disc, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 5 — Análise de Perdas
# ════════════════════════════════════════════════════════════════════════════════
with tab5:
    st.subheader("Transações com Prejuízo")

    loss_df = fdf[fdf["Profit"] < 0].copy()
    total_loss = loss_df["Profit"].sum()
    loss_pct_count = len(loss_df) / len(fdf) * 100
    loss_pct_value = abs(total_loss) / total_profit * 100 if total_profit > 0 else 0

    lk1, lk2, lk3 = st.columns(3)
    lk1.metric("Prejuízo Total", f"${total_loss:,.0f}", delta_color="off")
    lk2.metric("% de Transações com Prejuízo", f"{loss_pct_count:.1f}%")
    lk3.metric("Média de Desconto (prejuízo)", f"{loss_df['Discount'].mean()*100:.1f}%")

    col_l1, col_l2 = st.columns(2)
    with col_l1:
        loss_subcat = loss_df.groupby("Sub-Category")["Profit"].sum().reset_index().sort_values("Profit")
        fig_lsc = px.bar(loss_subcat, x="Profit", y="Sub-Category", orientation="h",
                          color="Profit", color_continuous_scale=["#d62728", "#fecc5c"],
                          title="Prejuízo por Sub-Categoria", text_auto=".2s")
        fig_lsc.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_lsc, use_container_width=True)

    with col_l2:
        loss_cust = (
            loss_df.groupby("Customer Name")["Profit"]
            .sum()
            .reset_index()
            .nsmallest(10, "Profit")
        )
        fig_lc = px.bar(loss_cust, x="Profit", y="Customer Name", orientation="h",
                         color="Profit", color_continuous_scale=["#d62728", "#fca582"],
                         title="Top 10 Clientes com Maior Prejuízo", text_auto=".2s")
        fig_lc.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig_lc, use_container_width=True)

    st.subheader("Relação Desconto × Lucro")
    fig_scatter = px.scatter(
        fdf.sample(min(2000, len(fdf)), random_state=42),
        x="Discount", y="Profit", color="Category",
        opacity=0.6, size="Sales",
        title="Dispersão: Desconto vs Lucro (amostra de até 2.000 pontos)",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_scatter.add_hline(y=0, line_dash="dash", line_color="red", annotation_text="Break-even")
    fig_scatter.update_layout(height=450)
    st.plotly_chart(fig_scatter, use_container_width=True)

    st.subheader("Detalhamento das Piores Transações")
    worst = (
        fdf[["Order Date", "Customer Name", "Product Name", "Category",
             "Sub-Category", "Sales", "Discount", "Profit", "COGS"]]
        .nsmallest(20, "Profit")
    )
    worst["Order Date"] = worst["Order Date"].dt.strftime("%d/%m/%Y")
    worst["Discount"] = worst["Discount"].map("{:.0%}".format)
    worst["Sales"] = worst["Sales"].map("${:,.2f}".format)
    worst["Profit"] = worst["Profit"].map("${:,.2f}".format)
    worst["COGS"] = worst["COGS"].map("${:,.2f}".format)
    st.dataframe(worst, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════════════════════════════
# TAB 6 — Logística
# ════════════════════════════════════════════════════════════════════════════════
with tab6:
    st.subheader("Eficiência Logística por Modo de Envio")

    ship = fdf.groupby("Ship Mode").agg(
        Vendas=("Sales", "sum"),
        Lucro=("Profit", "sum"),
        Pedidos=("Order ID", "nunique"),
        Dias_Medio=("Days_to_Ship", "mean"),
        Dias_Min=("Days_to_Ship", "min"),
        Dias_Max=("Days_to_Ship", "max"),
    ).reset_index().sort_values("Dias_Medio")
    ship["Margem"] = ship["Lucro"] / ship["Vendas"] * 100

    col_sh1, col_sh2 = st.columns(2)
    with col_sh1:
        fig_ship_d = px.bar(ship, x="Ship Mode", y="Dias_Medio",
                             color="Ship Mode", text=ship["Dias_Medio"].map("{:.1f}d".format),
                             title="Dias Médios de Envio por Modo",
                             color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_ship_d.update_layout(showlegend=False)
        st.plotly_chart(fig_ship_d, use_container_width=True)

    with col_sh2:
        fig_ship_v = px.bar(ship, x="Ship Mode", y="Vendas",
                             color="Margem", text_auto=".2s",
                             color_continuous_scale="RdYlGn",
                             title="Vendas por Modo (cor = margem %)")
        fig_ship_v.update_layout(coloraxis_showscale=True)
        st.plotly_chart(fig_ship_v, use_container_width=True)

    st.subheader("Distribuição de Dias de Envio")
    fig_box = px.box(fdf, x="Ship Mode", y="Days_to_Ship",
                      color="Ship Mode", points="outliers",
                      title="Distribuição de Dias para Envio",
                      color_discrete_sequence=px.colors.qualitative.Set2)
    fig_box.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_box, use_container_width=True)

    st.subheader("Tabela Resumo — Modos de Envio")
    display_ship = ship.copy()
    display_ship["Vendas"] = display_ship["Vendas"].map("${:,.0f}".format)
    display_ship["Lucro"] = display_ship["Lucro"].map("${:,.0f}".format)
    display_ship["Margem"] = display_ship["Margem"].map("{:.1f}%".format)
    display_ship["Dias_Medio"] = display_ship["Dias_Medio"].map("{:.1f}".format)
    display_ship.columns = ["Modo de Envio", "Vendas", "Lucro", "Pedidos",
                             "Dias Médio", "Min Dias", "Max Dias", "Margem"]
    st.dataframe(display_ship, use_container_width=True, hide_index=True)
