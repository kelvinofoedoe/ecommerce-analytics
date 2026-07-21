import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
import os

# ── Page config ───────────────────────────────────────────
st.set_page_config(
    page_title="Olist E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# ── Connection ────────────────────────────────────────────
@st.cache_resource
def get_engine():
    return create_engine('postgresql://postgres:Password#08@localhost:5432/olist_ecommerce')

engine = get_engine()

# ── Load data ─────────────────────────────────────────────
@st.cache_data
def load_kpis():
    query = """
    SELECT 
        COUNT(DISTINCT o.order_id) AS total_orders,
        ROUND(SUM(op.payment_value)::numeric, 2) AS total_revenue,
        ROUND(AVG(op.payment_value)::numeric, 2) AS avg_order_value,
        COUNT(DISTINCT c.customer_unique_id) AS total_customers
    FROM orders o
    JOIN order_payments op ON o.order_id = op.order_id
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    """
    return pd.read_sql(query, engine).iloc[0]

@st.cache_data
def load_rfm():
    query = """
    WITH rfm_base AS (
        SELECT c.customer_unique_id,
               MAX(o.order_purchase_timestamp::date) AS last_purchase_date,
               COUNT(DISTINCT o.order_id) AS frequency,
               ROUND(SUM(op.payment_value)::numeric, 2) AS monetary
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_payments op ON o.order_id = op.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_unique_id
    ),
    rfm_scores AS (
        SELECT customer_unique_id, monetary, frequency,
               ('2018-10-17'::date - last_purchase_date) AS recency_days,
               6 - NTILE(5) OVER (ORDER BY ('2018-10-17'::date - last_purchase_date) DESC) AS r_score,
               NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
               NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
        FROM rfm_base
    )
    SELECT CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champion'
        WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customer'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'Promising'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score <= 2 AND f_score <= 2 AND m_score >= 3 THEN 'Cannot Lose Them'
        WHEN r_score <= 1 THEN 'Lost'
        ELSE 'Needs Attention'
    END AS segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(monetary)::numeric, 2) AS avg_spend,
    ROUND(AVG(recency_days)::numeric, 0) AS avg_days_since_purchase
    FROM rfm_scores
    GROUP BY segment
    ORDER BY customer_count DESC
    """
    return pd.read_sql(query, engine)

@st.cache_data
def load_monthly_revenue():
    query = """
    SELECT DATE_TRUNC('month', o.order_purchase_timestamp::timestamp) AS month,
           ROUND(SUM(op.payment_value)::numeric, 2) AS monthly_revenue
    FROM orders o
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    AND o.order_purchase_timestamp::date BETWEEN '2017-01-01' AND '2018-08-31'
    GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp::timestamp)
    ORDER BY month
    """
    df = pd.read_sql(query, engine)
    df['month'] = pd.to_datetime(df['month'])
    return df

@st.cache_data
def load_top_categories():
    query = """
    SELECT ct.product_category_name_english AS category,
           ROUND(SUM(oi.price)::numeric, 2) AS total_revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN category_translation ct ON p.product_category_name = ct.product_category_name
    GROUP BY ct.product_category_name_english
    ORDER BY total_revenue DESC
    LIMIT 10
    """
    return pd.read_sql(query, engine)

# ── Header ────────────────────────────────────────────────
st.title("🛒 Olist E-Commerce Analytics Dashboard")
st.markdown("**Business Question:** Who are our most valuable customers and what's driving churn?")
st.divider()

# ── KPI Row ───────────────────────────────────────────────
kpis = load_kpis()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Orders", f"{int(kpis['total_orders']):,}")
col2.metric("Total Revenue", f"R${float(kpis['total_revenue']):,.0f}")
col3.metric("Avg Order Value", f"R${float(kpis['avg_order_value']):,.2f}")
col4.metric("Unique Customers", f"{int(kpis['total_customers']):,}")

st.divider()

# ── Row 1: Revenue + RFM ──────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("Monthly Revenue Growth")
    rev_df = load_monthly_revenue()
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(rev_df['month'], rev_df['monthly_revenue'], 
            marker='o', color='#3498db', linewidth=2.5)
    ax.fill_between(rev_df['month'], rev_df['monthly_revenue'], alpha=0.1, color='#3498db')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'R${x:,.0f}'))
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col2:
    st.subheader("Customer Segments")
    rfm_df = load_rfm()
    fig, ax = plt.subplots(figsize=(6, 4))
    colors = ['#e74c3c','#3498db','#9b59b6','#2ecc71','#e67e22','#1abc9c','#f39c12']
    ax.barh(rfm_df['segment'], rfm_df['customer_count'], color=colors)
    ax.set_xlabel('Customers')
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

st.divider()

# ── Row 2: Categories + RFM Table ─────────────────────────
col1, col2 = st.columns([2, 3])

with col1:
    st.subheader("Top 10 Categories by Revenue")
    cat_df = load_top_categories()
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.barh(cat_df['category'][::-1], cat_df['total_revenue'][::-1], color='#9b59b6')
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'R${x/1000:.0f}k'))
    plt.xticks(fontsize=8)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col2:
    st.subheader("RFM Segment Detail")
    rfm_display = rfm_df.copy()
    rfm_display.columns = ['Segment', 'Customers', 'Avg Spend (R$)', 'Avg Days Since Purchase']
    st.dataframe(rfm_display, use_container_width=True, hide_index=True)
    
    st.markdown("### Key Insight")
    st.warning("⚠️ 24.6% of customers are **At Risk** — they spent well but are showing churn signals. Targeted re-engagement campaigns could recover significant revenue.")

st.divider()
st.caption("Data source: Olist Brazilian E-Commerce Dataset | Analysis by Kelvin Ofoe Doe")
