import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
import os

# Connection
engine = create_engine('postgresql://postgres:Password#08@localhost:5432/olist_ecommerce')

# Output folder
os.makedirs('charts', exist_ok=True)

# Style
sns.set_theme(style='whitegrid')
plt.rcParams['figure.dpi'] = 150

# ── 1. RFM Segment Distribution ──────────────────────────
rfm_query = """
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
COUNT(*) AS customer_count
FROM rfm_scores
GROUP BY segment
ORDER BY customer_count DESC;
"""

rfm_df = pd.read_sql(rfm_query, engine)

fig, ax = plt.subplots(figsize=(10, 6))
colors = ['#2ecc71','#3498db','#9b59b6','#e67e22','#e74c3c','#1abc9c','#f39c12']
bars = ax.barh(rfm_df['segment'], rfm_df['customer_count'], color=colors)
ax.set_xlabel('Number of Customers')
ax.set_title('Customer Segments — RFM Analysis', fontsize=14, fontweight='bold')
for bar, val in zip(bars, rfm_df['customer_count']):
    ax.text(bar.get_width() + 100, bar.get_y() + bar.get_height()/2,
            f'{val:,}', va='center', fontsize=9)
plt.tight_layout()
plt.savefig('charts/rfm_segments.png')
plt.close()
print('✓ RFM segment chart saved')

# ── 2. Monthly Revenue Growth ─────────────────────────────
revenue_query = """
SELECT DATE_TRUNC('month', o.order_purchase_timestamp::timestamp) AS month,
       ROUND(SUM(op.payment_value)::numeric, 2) AS monthly_revenue
FROM orders o
JOIN order_payments op ON o.order_id = op.order_id
WHERE o.order_status = 'delivered'
AND o.order_purchase_timestamp::date BETWEEN '2017-01-01' AND '2018-08-31'
GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp::timestamp)
ORDER BY month;
"""

rev_df = pd.read_sql(revenue_query, engine)
rev_df['month'] = pd.to_datetime(rev_df['month'])

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(rev_df['month'], rev_df['monthly_revenue'], marker='o', 
        color='#3498db', linewidth=2.5, markersize=6)
ax.fill_between(rev_df['month'], rev_df['monthly_revenue'], alpha=0.1, color='#3498db')
ax.set_title('Monthly Revenue Growth (Jan 2017 — Aug 2018)', fontsize=14, fontweight='bold')
ax.set_xlabel('Month')
ax.set_ylabel('Revenue (R$)')
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'R${x:,.0f}'))
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('charts/monthly_revenue.png')
plt.close()
print('✓ Monthly revenue chart saved')

# ── 3. Top 10 Categories by Revenue ──────────────────────
cat_query = """
SELECT ct.product_category_name_english AS category,
       ROUND(SUM(oi.price)::numeric, 2) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN category_translation ct ON p.product_category_name = ct.product_category_name
GROUP BY ct.product_category_name_english
ORDER BY total_revenue DESC
LIMIT 10;
"""

cat_df = pd.read_sql(cat_query, engine)

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(cat_df['category'][::-1], cat_df['total_revenue'][::-1], color='#9b59b6')
ax.set_xlabel('Total Revenue (R$)')
ax.set_title('Top 10 Product Categories by Revenue', fontsize=14, fontweight='bold')
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'R${x:,.0f}'))
plt.tight_layout()
plt.savefig('charts/top_categories.png')
plt.close()
print('✓ Top categories chart saved')

# ── 4. Customer Spend Distribution ───────────────────────
spend_query = """
SELECT ROUND(SUM(op.payment_value)::numeric, 2) AS total_spend
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_payments op ON o.order_id = op.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_unique_id
HAVING SUM(op.payment_value) < 1000;
"""

spend_df = pd.read_sql(spend_query, engine)

fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(spend_df['total_spend'], bins=50, color='#e67e22', edgecolor='white')
ax.set_xlabel('Total Customer Spend (R$)')
ax.set_ylabel('Number of Customers')
ax.set_title('Customer Spend Distribution (under R$1,000)', fontsize=14, fontweight='bold')
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'R${x:,.0f}'))
plt.tight_layout()
plt.savefig('charts/spend_distribution.png')
plt.close()
print('✓ Spend distribution chart saved')

print('\nAll charts saved to charts/ folder')