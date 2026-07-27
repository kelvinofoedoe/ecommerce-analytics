# E-Commerce Customer Analytics
### Identifying High-Value Customers and Churn Drivers Using SQL, Python and Streamlit


## Business Problem

Olist is a Brazilian e-commerce marketplace that grew rapidly between 2016 and 2018. This project analyses over 100,000 real transactions to answer a core business question:

**Who are the most valuable customers, and what is driving churn?**


## Key Findings

- 96.9% of customers never returned after their first purchase
- 24.6% of customers are At Risk, with an average spend of R$240 but clear churn signals
- Revenue grew 8x from January 2017 to November 2017, then plateaued, suggesting acquisition was strong but retention failed
- Health and Beauty was the highest revenue category at R$1.26 million
- Average delivery time was 12.6 days, which likely contributes to low repeat purchase rates
- Sao Paulo accounted for 42% of all customers, a heavy geographic concentration


## Tools and Technologies

 Area - Tools 

 Database - PostgreSQL 17 
 Analysis - SQL (window functions, CTEs, aggregations) 
 Programming - Python (pandas, SQLAlchemy, matplotlib, seaborn) 
 Dashboard - Streamlit 
 Version Control - Git and GitHub 


## Methodology

### 1. Exploratory Data Analysis
Analysed 99,441 orders across 9 relational tables using SQL. Identified revenue trends, order status breakdown, top product categories and geographic distribution of customers.

### 2. RFM Customer Segmentation
Built a full RFM (Recency, Frequency, Monetary) model entirely in SQL using window functions. Scored every customer from 1 to 5 on each dimension using NTILE and assigned them to one of seven segments: Champion, Loyal Customer, Promising, At Risk, Cannot Lose Them, Needs Attention, and Lost.

### 3. Visualisation and Dashboard
Built four analytical charts using matplotlib and seaborn. Deployed an interactive Streamlit dashboard that connects live to the PostgreSQL database and displays KPIs, revenue trends, customer segments and category performance.


## Project Structure

    ecommerce-analytics/
    
    - load_data.py          # Loads 9 CSV files into PostgreSQL
    - exploration.sql       # 8 EDA queries
    - rfm_analysis.sql      # RFM segmentation model
    - visualisations.py     # Chart generation
    - dashboard.py          # Streamlit interactive dashboard
    - charts/               # Exported chart images


## How to Run

Prerequisites: PostgreSQL 17 and Python 3 with pandas, sqlalchemy, psycopg2-binary, matplotlib, seaborn and streamlit installed.

    # Clone the repo
    git clone https://github.com/kelvinofoedoe/ecommerce-analytics.git
    cd ecommerce-analytics

    # Download the Olist dataset from Kaggle and place CSV files in archive-2/
    # https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

    # Load data into PostgreSQL
    python load_data.py

    # Run EDA queries
    psql -U admin -d olist_ecommerce -f exploration.sql

    # Launch dashboard
    streamlit run dashboard.py


## Business Recommendations

Based on the analysis, four actions stand out:

1. Re-engage At Risk customers. There are 22,923 of them with an average spend of R$240. Personalised email campaigns targeting this group could recover significant revenue.

2. Investigate delivery times. An average of 12.6 days is high for e-commerce. Reducing this is likely the single biggest lever for improving retention.

3. Double down on Health and Beauty. It is the highest revenue category with strong order volume. A loyalty programme here would have outsized impact.

4. Expand beyond Sao Paulo. Having 42% of customers in one city is a concentration risk. Targeted regional marketing could diversify the customer base.


## Contact

Kelvin Ofoe Doe
MSc Artificial Intelligence and Data Science
kelvinofoedoe@gmail.com
linkedin.com/in/kelvindoeofoe
github.com/kelvinofoedoe