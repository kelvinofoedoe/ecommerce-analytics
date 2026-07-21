-- ================================================
-- RFM CUSTOMER SEGMENTATION
-- Scores every customer on Recency, Frequency
-- and Monetary value, then assigns segments
-- ================================================

-- Step 1: Calculate raw RFM metrics per customer
WITH rfm_base AS (
    SELECT
        c.customer_unique_id,
        MAX(o.order_purchase_timestamp::date) AS last_purchase_date,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(op.payment_value)::numeric, 2) AS monetary
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),

-- Step 2: Calculate recency in days from last purchase
rfm_recency AS (
    SELECT
        customer_unique_id,
        last_purchase_date,
        ('2018-10-17'::date - last_purchase_date) AS recency_days,
        frequency,
        monetary
    FROM rfm_base
),

-- Step 3: Score each metric 1-5 using NTILE
rfm_scores AS (
    SELECT
        customer_unique_id,
        recency_days,
        frequency,
        monetary,
        -- Lower recency = better (bought recently), so reverse the score
        6 - NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_recency
),

-- Step 4: Combine scores and assign segments
rfm_segments AS (
    SELECT
        customer_unique_id,
        recency_days,
        frequency,
        monetary,
        r_score,
        f_score,
        m_score,
        (r_score + f_score + m_score) AS total_score,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champion'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal Customer'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'Promising'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN r_score <= 2 AND f_score <= 2 AND m_score >= 3 THEN 'Cannot Lose Them'
            WHEN r_score <= 1 THEN 'Lost'
            ELSE 'Needs Attention'
        END AS segment
    FROM rfm_scores
)

-- Final output: segment summary
SELECT
    segment,
    COUNT(*) AS customer_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage,
    ROUND(AVG(monetary)::numeric, 2) AS avg_spend,
    ROUND(AVG(frequency)::numeric, 2) AS avg_orders,
    ROUND(AVG(recency_days)::numeric, 0) AS avg_days_since_purchase
FROM rfm_segments
GROUP BY segment
ORDER BY avg_spend DESC;