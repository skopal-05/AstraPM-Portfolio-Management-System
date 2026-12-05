import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.engine import PortfolioSimulation

st.set_page_config(page_title="AstraPM | Wealth Intelligence",page_icon="◈",layout="wide")
st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 10% 0%, #172b43 0%, #0b1220 36%, #080d17 100%); color:#e8eef7;}
.block-container {padding-top:1.4rem; max-width:1500px;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#17263a,#101b2b);border:1px solid #263b55;padding:17px 18px;border-radius:13px;}
[data-testid="stMetricLabel"] {color:#9fb2c9;}
[data-testid="stMetricValue"] {color:#f2f6fc;}
section[data-testid="stSidebar"] {background:#0d1726;border-right:1px solid #26384e;}
h1,h2,h3 {letter-spacing:-.03em;}
div[data-testid="stTabs"] button {font-weight:600;}
.small-muted {color:#92a6bf;font-size:13px;}
.hero {padding:20px 24px;border:1px solid #263b55;border-radius:18px;background:linear-gradient(115deg,rgba(26,54,82,.9),rgba(13,25,42,.9));}
.pill {display:inline-block;padding:4px 10px;border:1px solid #31516e;border-radius:30px;color:#8edbc9;font-size:12px;}
</style>
""",unsafe_allow_html=True)

@st.cache_data
def load():
    return PortfolioSimulation().run()

result=load()
s=result["summary"]
monthly=pd.DataFrame(result["monthly"])
clients=pd.DataFrame(result["clients"])
audit=pd.DataFrame(result["audit"])
agents=pd.DataFrame(result["agent_events"])
stress=pd.DataFrame(result["stress"])

with st.sidebar:
    st.markdown("## ◈ AstraPM")
    st.caption("WEALTH INTELLIGENCE PLATFORM")
    st.markdown("---")
    st.markdown("**Simulation controls**")
    st.write("50 client mandates")
    st.write("24 monthly periods")
    st.write("6 synthetic asset classes")
    if st.button("↻ Re-run deterministic model",use_container_width=True):
        st.cache_data.clear(); st.rerun()
    st.markdown("---")
    st.caption("MODEL STATUS")
    st.success("All services operational")
    st.caption("Synthetic data · Fixed seed · Research build 2.0")

st.markdown('<div class="hero"><span class="pill">YUBI ENGINEERING CHALLENGE · PROBLEM 05</span><h1 style="margin:12px 0 4px 0;">Autonomous Portfolio Intelligence</h1><div class="small-muted">Multi-agent mandate orchestration · Constrained optimization · Independent compliance · 24-month simulation</div></div>',unsafe_allow_html=True)
st.write("")
k1,k2,k3,k4,k5=st.columns(5)
k1.metric("Assets under management",f"₹{s['final_value']/1e7:,.2f} Cr",f"{s['total_return']:.2%} total return")
k2.metric("Annualized return",f"{s['cagr']:.2%}")
k3.metric("Sharpe ratio",f"{s['sharpe']:.2f}")
k4.metric("Max drawdown",f"{s['max_drawdown']:.2%}")
k5.metric("Compliance breaches",f"{s['executed_compliance_breaches']}", "Hard-gated executions")

k6,k7,k8,k9=st.columns(4)
k6.metric("Client mandates",s["clients"])
k7.metric("Orders executed",f"{s['orders_executed']:,}",f"{s['orders_rejected']} rejected")
k8.metric("Annualized volatility",f"{s['volatility']:.2%}")
k9.metric("Excess vs benchmark",f"{s['excess_return']:.2%}")

tabs=st.tabs(["Executive Overview","Portfolio Intelligence","Risk & Stress Lab","Agent Operations","Execution & Audit"])
with tabs[0]:
    left,right=st.columns([1.8,1])
    with left:
        st.subheader("Portfolio trajectory")
        fig=go.Figure()
        fig.add_trace(go.Scatter(x=monthly.month,y=monthly.portfolio_value/1e7,name="AstraPM",mode="lines",line=dict(width=3,color="#51d6b2")))
        fig.add_trace(go.Scatter(x=monthly.month,y=monthly.benchmark_value/1e7,name="Policy benchmark",mode="lines",line=dict(width=2,color="#8ca5c4",dash="dot")))
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(10,18,30,.35)",height=360,
            margin=dict(l=10,r=10,t=25,b=10),yaxis_title="Portfolio value (₹ Cr)",xaxis_title="Simulation month",legend=dict(orientation="h",y=1.12))
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("Risk profile mix")
        tier=clients.groupby("risk_tier").size().reset_index(name="accounts")
        fig2=px.pie(tier,names="risk_tier",values="accounts",hole=.68,color_discrete_sequence=["#51d6b2","#6c91d5","#e3b86b"])
        fig2.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=360,margin=dict(l=5,r=5,t=25,b=5),showlegend=True)
        st.plotly_chart(fig2,use_container_width=True)
    st.subheader("Portfolio health")
    a,b,c=st.columns(3)
    a.metric("Sortino ratio",f"{s['sortino']:.2f}")
    b.metric("Historical VaR (95%)",f"{s['var_95']:.2%}")
    c.metric("Historical CVaR (95%)",f"{s['cvar_95']:.2%}")
    st.caption("All performance figures are generated from deterministic synthetic returns. They are not forecasts.")

with tabs[1]:
    st.subheader("Client mandate explorer")
    selected=st.selectbox("Select client account",clients.client_id.tolist())
    row=clients[clients.client_id==selected].iloc[0]
    a,b,c,d=st.columns(4)
    a.metric("Risk tier",row.risk_tier.title())
    b.metric("Final value",f"₹{row.final_value:,.0f}")
    c.metric("CAGR",f"{row.cagr:.2%}")
    d.metric("Max drawdown",f"{row.max_drawdown:.2%}")
    st.write(f"**Mandate:** {int(row.horizon_years)}-year horizon · {row.liquidity_reserve:.0%} liquidity reserve · Restricted: {row.restricted_assets}")
    st.subheader("Account performance distribution")
    fig=px.histogram(clients,x="total_return",color="risk_tier",nbins=18,barmode="overlay",opacity=.8,
        color_discrete_sequence=["#51d6b2","#6c91d5","#e3b86b"])
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=320,xaxis_title="Cumulative return",yaxis_title="Accounts")
    st.plotly_chart(fig,use_container_width=True)
    st.dataframe(clients.sort_values("cagr",ascending=False),use_container_width=True,height=300)

with tabs[2]:
    st.subheader("Portfolio risk diagnostics")
    x,y,z=st.columns(3)
    x.metric("Annualized volatility",f"{s['volatility']:.2%}")
    y.metric("95% VaR",f"{s['var_95']:.2%}")
    z.metric("95% CVaR",f"{s['cvar_95']:.2%}")
    st.markdown("#### Deterministic scenario analysis")
    st.caption("Instantaneous shock applied to current synthetic account allocations; not a forecast.")
    st.dataframe(stress.style.format({"portfolio_loss":"₹{:,.0f}","loss_pct":"{:.2%}","stressed_value":"₹{:,.0f}"}),use_container_width=True)
    fig=px.bar(stress,x="scenario",y="loss_pct",color="loss_pct",color_continuous_scale=["#51d6b2","#e3b86b","#e36b78"])
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=300,yaxis_tickformat=".0%")
    st.plotly_chart(fig,use_container_width=True)
    st.markdown("#### Drawdown by account")
    fig=px.box(clients,x="risk_tier",y="max_drawdown",color="risk_tier",color_discrete_sequence=["#51d6b2","#6c91d5","#e3b86b"])
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=300,yaxis_tickformat=".0%")
    st.plotly_chart(fig,use_container_width=True)

with tabs[3]:
    st.subheader("Multi-agent decision operations")
    st.markdown("Market regime → Research estimates → Constrained optimizer → Risk assessment → Suitability → Compliance gateway → Execution")
    counts=audit.groupby(["status"]).size().reset_index(name="decisions")
    p,q=st.columns([1,1.4])
    with p:
        fig=px.pie(counts,names="status",values="decisions",hole=.65,color_discrete_sequence=["#51d6b2","#e36b78"])
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=300,margin=dict(t=10,b=10,l=5,r=5))
        st.plotly_chart(fig,use_container_width=True)
    with q:
        regime=audit.groupby(["regime","status"]).size().reset_index(name="count")
        fig=px.bar(regime,x="regime",y="count",color="status",barmode="group",color_discrete_sequence=["#51d6b2","#e36b78"])
        fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",height=300,margin=dict(t=10,b=10,l=5,r=5))
        st.plotly_chart(fig,use_container_width=True)
    st.markdown("#### Latest decision traces")
    st.dataframe(agents.tail(40),use_container_width=True,height=350)

with tabs[4]:
    st.subheader("Order management & audit ledger")
    f1,f2=st.columns(2)
    status_filter=f1.multiselect("Order status",audit.status.unique().tolist(),default=audit.status.unique().tolist())
    client_filter=f2.selectbox("Client filter",["All clients"]+sorted(audit.client_id.unique().tolist()))
    view=audit[audit.status.isin(status_filter)]
    if client_filter!="All clients": view=view[view.client_id==client_filter]
    st.dataframe(view.sort_values(["month","client_id"],ascending=[False,True]),use_container_width=True,height=430)
    st.download_button("Download complete order audit CSV",audit.to_csv(index=False).encode(),file_name="astrapm_order_audit.csv",mime="text/csv")
    st.download_button("Download client performance CSV",clients.to_csv(index=False).encode(),file_name="astrapm_client_metrics.csv",mime="text/csv")

st.markdown("---")
st.caption("AstraPM 2.0 · Research simulation · Synthetic data · No live execution · All portfolio decisions are illustrative.")
