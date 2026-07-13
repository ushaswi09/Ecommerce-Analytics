import sqlite3

def format_row(row, widths):
    return " | ".join(str(val).ljust(w) for val, w in zip(row, widths))

def run_verification(db_path="ecommerce.db", queries_path="sql/queries.sql"):
    print("Connecting to database...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"Reading queries from {queries_path}...")
    with open(queries_path, 'r') as f:
        content = f.read()
        
    # Split queries by semicolon, filtering out empty strings and comments
    raw_statements = content.split(';')
    statements = []
    for stmt in raw_statements:
        clean_stmt = ""
        for line in stmt.split('\n'):
            if not line.strip().startswith('--'):
                clean_stmt += line + "\n"
        if clean_stmt.strip():
            statements.append(clean_stmt.strip())
    
    query_names = [
        "1. Monthly Revenue by Product Category (Sample / First 15 rows)",
        "2. Repeat Customer Rate",
        "3. Top 10 Products by Revenue",
        "4. Average Order Value (AOV) Trends (Sample / First 12 rows)",
        "5. RFM Metrics (Recency, Frequency, Monetary) - Top 15 Customers"
    ]
    
    for idx, stmt in enumerate(statements):
        if idx >= len(query_names):
            break
            
        print(f"\n{'='*60}")
        print(f"Running Query: {query_names[idx]}")
        print(f"{'='*60}")
        
        try:
            cursor.execute(stmt)
            headers = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            
            # Apply limit for display of large tables
            limit = None
            if "Monthly Revenue" in query_names[idx]:
                limit = 15
            elif "AOV Trends" in query_names[idx]:
                limit = 12
                
            display_rows = rows[:limit] if limit else rows
            
            # Compute column widths
            col_widths = [len(h) for h in headers]
            for row in display_rows:
                for col_idx, val in enumerate(row):
                    col_widths[col_idx] = max(col_widths[col_idx], len(str(val)))
            
            # Print headers
            header_line = format_row(headers, col_widths)
            print(header_line)
            print("-" * len(header_line))
            
            # Print rows
            for row in display_rows:
                print(format_row(row, col_widths))
                
            if limit and len(rows) > limit:
                print(f"... and {len(rows) - limit} more rows.")
                
        except Exception as e:
            print(f"Error running query {idx + 1}: {e}")
            
    conn.close()

if __name__ == "__main__":
    run_verification()
