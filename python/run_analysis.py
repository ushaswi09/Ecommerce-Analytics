import sqlite3
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set plotting style
sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)

def load_data(db_path="ecommerce.db"):
    print("Connecting to database and loading data...")
    conn = sqlite3.connect(db_path)
    
    # 1. Load orders and customer data for RFM
    query_rfm = """
    WITH reference_date AS (
        SELECT MAX(order_date) AS max_date FROM orders
    )
    SELECT 
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.churned,
        JULIANDAY((SELECT max_date FROM reference_date)) - JULIANDAY(MAX(o.order_date)) AS recency,
        COUNT(o.order_id) AS frequency,
        SUM(o.total_amount) AS monetary
    FROM customers c
    LEFT JOIN orders o ON c.customer_id = o.customer_id AND o.status NOT IN ('cancelled', 'returned')
    GROUP BY c.customer_id;
    """
    df_rfm = pd.read_sql_query(query_rfm, conn)
    
    # 2. Load monthly category sales
    query_sales = """
    SELECT 
        c.name AS category_name,
        strftime('%Y-%m', o.order_date) AS order_month,
        SUM(oi.quantity * oi.unit_price) AS net_revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN categories c ON p.category_id = c.category_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.status NOT IN ('cancelled', 'returned')
    GROUP BY c.name, order_month
    ORDER BY order_month, c.name;
    """
    df_sales = pd.read_sql_query(query_sales, conn)
    
    conn.close()
    return df_rfm, df_sales

def perform_rfm_segmentation(df):
    print("Performing RFM Segmentation...")
    # Fill NaNs for customers with 0 orders
    df['recency'] = df['recency'].fillna(999)
    df['frequency'] = df['frequency'].fillna(0)
    df['monetary'] = df['monetary'].fillna(0)
    
    # Calculate quantiles (scores 1-5)
    # Recency: lower is better (5 is most recent, 1 is least recent)
    # We use qcut, but handle duplicates by ranking if needed, or custom bins
    try:
        df['R_score'] = pd.qcut(df['recency'], 5, labels=[5, 4, 3, 2, 1])
    except ValueError:
        # Fallback if quantiles are not unique
        df['R_score'] = pd.cut(df['recency'], bins=5, labels=[5, 4, 3, 2, 1])
        
    # Frequency: higher is better
    # Since frequency has many duplicate low values (like 1 order), we use custom binning or rank method
    df['F_score'] = pd.qcut(df['frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
    
    # Monetary: higher is better
    df['M_score'] = pd.qcut(df['monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
    
    # Convert scores to int
    df['R_score'] = df['R_score'].astype(int)
    df['F_score'] = df['F_score'].astype(int)
    df['M_score'] = df['M_score'].astype(int)
    
    # Define Segment Mapping based on R and F scores
    def map_segment(row):
        r, f = row['R_score'], row['F_score']
        
        if r >= 4 and f >= 4:
            return 'Champions'
        elif r >= 3 and f >= 3:
            return 'Loyal Customers'
        elif r >= 3 and f >= 1:
            return 'Potential Loyalists'
        elif r >= 4 and f == 1:
            return 'New Customers'
        elif r == 3 and f == 1:
            return 'Promising'
        elif r == 2 and f >= 2:
            return 'Needs Attention'
        elif r == 2 and f == 1:
            return 'About to Sleep'
        elif r == 1 and f >= 4:
            return 'Cant Lose Them'
        elif r == 1 and f >= 2:
            return 'At Risk / Hibernating'
        else:
            return 'Lost / Churned'

    df['Segment'] = df.apply(map_segment, axis=1)
    return df

def analyze_and_plot(df_rfm, df_sales):
    print("Analyzing segments and generating plots...")
    
    # --- 1. Customer Segment Analysis ---
    segment_summary = df_rfm.groupby('Segment').agg(
        customer_count=('customer_id', 'count'),
        total_revenue=('monetary', 'sum'),
        avg_revenue=('monetary', 'mean'),
        churn_rate=('churned', 'mean')
    ).reset_index()
    
    # Sort by total revenue
    segment_summary = segment_summary.sort_values(by='total_revenue', ascending=False)
    
    print("\n--- Customer Segment Revenue Contribution ---")
    print(segment_summary.to_string(index=False, formatters={
        'total_revenue': lambda x: f"${x:,.2f}",
        'avg_revenue': lambda x: f"${x:,.2f}",
        'churn_rate': lambda x: f"{x*100:.1f}%"
    }))
    
    # Plot 1: Revenue by Customer Segment
    plt.figure(figsize=(12, 6))
    sns.barplot(data=segment_summary, x='total_revenue', y='Segment', palette='viridis')
    plt.title('Total Revenue Contribution by Customer Segment', fontsize=14, fontweight='bold')
    plt.xlabel('Total Revenue ($)', fontsize=12)
    plt.ylabel('RFM Segment', fontsize=12)
    plt.tight_layout()
    plt.savefig('customer_segments_revenue.png', dpi=150)
    plt.close()
    
    # Plot 2: Churn Rate by Customer Segment
    plt.figure(figsize=(12, 6))
    sns.barplot(data=segment_summary, x='Segment', y='churn_rate', palette='Reds_r')
    plt.title('Churn Rate by Customer Segment', fontsize=14, fontweight='bold')
    plt.xlabel('RFM Segment', fontsize=12)
    plt.ylabel('Churn Rate (Ratio)', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig('churn_by_segment.png', dpi=150)
    plt.close()
    
    # --- 2. Seasonality / Category Trends ---
    # Pivot sales data to get months on X-axis and categories as lines
    sales_pivot = df_sales.pivot(index='order_month', columns='category_name', values='net_revenue').fillna(0)
    
    # Plot 3: Seasonal Performance
    plt.figure(figsize=(14, 7))
    for col in sales_pivot.columns:
        plt.plot(sales_pivot.index, sales_pivot[col], marker='o', label=col, linewidth=2)
        
    plt.title('Monthly Net Revenue Trends by Product Category', fontsize=14, fontweight='bold')
    plt.xlabel('Month', fontsize=12)
    plt.ylabel('Net Revenue ($)', fontsize=12)
    plt.xticks(rotation=45)
    plt.legend(title='Category', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig('monthly_category_revenue.png', dpi=150)
    plt.close()
    
    print("\nVisualizations saved successfully in workspace:")
    print("- customer_segments_revenue.png")
    print("- churn_by_segment.png")
    print("- monthly_category_revenue.png")

if __name__ == "__main__":
    df_rfm, df_sales = load_data()
    df_rfm = perform_rfm_segmentation(df_rfm)
    analyze_and_plot(df_rfm, df_sales)
