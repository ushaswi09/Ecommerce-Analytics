import os
import sqlite3
import random
from datetime import datetime, timedelta
from faker import Faker

# Set random seed for reproducibility
random.seed(42)
Faker.seed(42)

class ECommerceDataGenerator:
    def __init__(self, db_path="ecommerce.db", schema_path="schema.sql"):
        self.db_path = db_path
        self.schema_path = schema_path
        self.fake = Faker()
        self.conn = None
        self.cursor = None

        # Data stores
        self.categories = []
        self.products = []
        self.customers = []
        self.orders = []
        self.order_items = []
        self.payments = []
        self.reviews = []
        self.inventory = {}

    def connect_db(self):
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        # Enable foreign keys
        self.cursor.execute("PRAGMA foreign_keys = ON;")

    def initialize_schema(self):
        print(f"Initializing database schema from {self.schema_path}...")
        with open(self.schema_path, 'r') as f:
            schema_sql = f.read()
        self.cursor.executescript(schema_sql)
        self.conn.commit()

    def generate_categories(self):
        print("Generating categories...")
        categories_data = [
            ("Electronics", "Laptops, smartphones, headphones, smartwatches, and other gadgets."),
            ("Apparel", "Clothing, shoes, jackets, and accessories for men, women, and kids."),
            ("Home & Kitchen", "Cookware, small kitchen appliances, home decor, and bedding."),
            ("Books", "Fiction, non-fiction, academic textbooks, and children's literature."),
            ("Beauty & Personal Care", "Skincare products, cosmetics, hair care, and styling tools."),
            ("Sports & Outdoors", "Fitness equipment, camping gear, outdoor apparel, and activewear.")
        ]
        
        for name, desc in categories_data:
            self.cursor.execute(
                "INSERT INTO categories (name, description) VALUES (?, ?);",
                (name, desc)
            )
            self.categories.append({
                "id": self.cursor.lastrowid,
                "name": name
            })
        self.conn.commit()
        print(f"Created {len(self.categories)} categories.")

    def generate_products(self):
        print("Generating products...")
        # Fixed templates for products under each category to make data realistic
        product_templates = {
            "Electronics": [
                ("ProBook Laptop 15\"", 999.99), ("Quantum Smartphone", 699.99),
                ("Noise-Cancelling Headphones", 199.99), ("SmartFit Watch v4", 149.99),
                ("Wireless Charging Pad", 29.99), ("4K UltraHD Projector", 499.99),
                ("Bluetooth Portable Speaker", 59.99), ("Ergonomic Mechanical Keyboard", 89.99),
                ("UltraWide Gaming Monitor 34\"", 349.99), ("HD Web Camera with Mic", 49.99)
            ],
            "Apparel": [
                ("Classic Denim Jeans", 49.99), ("Organic Cotton T-Shirt", 19.99),
                ("Waterproof Trail Running Shoes", 89.99), ("All-Weather Fleece Jacket", 69.99),
                ("Leather Dress Belt", 24.99), ("Crew Neck Sweatshirt", 34.99),
                ("Athletic Workout Shorts", 19.99), ("Wool Blend Winter Scarf", 14.99),
                ("Polarized Sunglasses", 39.99), ("Canvas Casual Backpack", 29.99)
            ],
            "Home & Kitchen": [
                ("Stainless Steel Cookware Set (10-pc)", 149.99), ("High-Speed Blender 1200W", 79.99),
                ("Robot Vacuum Cleaner", 229.99), ("Memory Foam Queen Pillow", 29.99),
                ("Ceramic Coffee Mug Set", 19.99), ("Air Fryer XL 5.8QT", 99.99),
                ("Digital Kitchen Scale", 14.99), ("Self-Watering Indoor Planter", 24.99),
                ("LED Desk Lamp with USB Port", 34.99), ("Microfiber Bedsheet Set (Queen)", 39.99)
            ],
            "Books": [
                ("The Silent Horizon (Sci-Fi)", 14.99), ("Data Science Blueprint", 44.99),
                ("Mastery of Mindset (Self-Help)", 18.99), ("Echoes of History (Historical Fiction)", 12.99),
                ("Culinary Masterclass (Cookbook)", 29.99), ("The Startup Playbook", 19.99),
                ("Shadows in the Woods (Thriller)", 9.99), ("Python Coding Basics", 34.99),
                ("A Guide to Healthy Living", 15.99), ("Chronicles of Eldoria (Fantasy)", 16.99)
            ],
            "Beauty & Personal Care": [
                ("Hydrating Hyaluronic Serum", 22.99), ("Mineral Sunscreen SPF 50", 18.99),
                ("Sonic Facial Cleansing Brush", 45.00), ("Matte Liquid Lipstick Set", 28.00),
                ("Organic Argan Hair Oil", 16.99), ("Electric Rotary Shaver", 59.99),
                ("Charcoal Clay Face Mask", 12.99), ("Moisturizing Body Lotion", 14.99),
                ("Lavender Essential Oil Diffuser", 24.99), ("Herbal Extract Shampoo", 10.99)
            ],
            "Sports & Outdoors": [
                ("Ultralight 2-Person Camping Tent", 119.99), ("All-Terrain Sleeping Pad", 49.99),
                ("Premium Yoga Mat 1/4-inch", 24.99), ("Adjustable Dumbbell Set (Pair)", 189.99),
                ("Stainless Steel Insulated Bottle", 19.99), ("Resistant Loop Bands Set", 12.99),
                ("Waterproof Hiking Backpack 50L", 79.99), ("Foldable Camp Chair", 29.99),
                ("LED Headlamp 1000 Lumens", 15.99), ("Speed-Jump Skipping Rope", 9.99)
            ]
        }

        # Date parameters: products created 2+ years ago so they are active throughout the order timeline
        base_product_date = datetime.now() - timedelta(days=800)

        for cat in self.categories:
            cat_id = cat["id"]
            cat_name = cat["name"]
            templates = product_templates.get(cat_name, [])
            
            for name, price in templates:
                # Add slight random fluctuation to standard price templates
                adjusted_price = round(price * random.uniform(0.95, 1.05), 2)
                created_at = base_product_date + timedelta(days=random.randint(0, 30))
                
                self.cursor.execute(
                    """INSERT INTO products (category_id, name, description, price, created_at)
                       VALUES (?, ?, ?, ?, ?);""",
                    (cat_id, name, f"High-quality {name.lower()} suitable for daily use.", adjusted_price, created_at.strftime('%Y-%m-%d %H:%M:%S'))
                )
                prod_id = self.cursor.lastrowid
                self.products.append({
                    "id": prod_id,
                    "price": adjusted_price,
                    "category_id": cat_id
                })
                
                # Create corresponding inventory
                # Fast moving items (Electronics, Beauty) have different stock configurations
                is_fast_moving = cat_name in ["Electronics", "Beauty & Personal Care"]
                stock_qty = random.randint(100, 500) if is_fast_moving else random.randint(50, 200)
                reorder_pt = random.randint(20, 50) if is_fast_moving else random.randint(10, 25)
                
                self.cursor.execute(
                    """INSERT INTO inventory (product_id, stock_quantity, reorder_point, last_restocked)
                       VALUES (?, ?, ?, ?);""",
                    (prod_id, stock_qty, reorder_pt, created_at.strftime('%Y-%m-%d %H:%M:%S'))
                )
                
        self.conn.commit()
        print(f"Created {len(self.products)} products and inventory records.")

    def generate_customers(self, count=8000):
        print(f"Generating {count} customers...")
        start_date = datetime.now() - timedelta(days=730)  # last 2 years
        customers_batch = []
        
        # We will track emails to guarantee uniqueness
        emails = set()
        
        for i in range(count):
            first_name = self.fake.first_name()
            last_name = self.fake.last_name()
            
            # Form clean email
            email_base = f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 9999)}"
            email = f"{email_base}@{self.fake.free_email_domain()}"
            while email in emails:
                email_base = f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 99999)}"
                email = f"{email_base}@{self.fake.free_email_domain()}"
            emails.add(email)
            
            # Customers sign up over the last 2 years
            signup_days_offset = random.randint(0, 700)
            signup_date = start_date + timedelta(days=signup_days_offset, hours=random.randint(0, 23))
            
            state = self.fake.state_abbr()
            city = self.fake.city()
            postal_code = self.fake.zipcode_in_state(state)
            
            # Default churned to 0 for now. We will recalculate it at the end of generation based on order frequency.
            customers_batch.append((first_name, last_name, email, signup_date.strftime('%Y-%m-%d %H:%M:%S'), state, city, postal_code, 0))
            
        self.cursor.executemany(
            """INSERT INTO customers (first_name, last_name, email, signup_date, state, city, postal_code, churned)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
            customers_batch
        )
        self.conn.commit()
        
        # Load customer IDs and signup dates from DB
        self.cursor.execute("SELECT customer_id, signup_date FROM customers;")
        rows = self.cursor.fetchall()
        for row in rows:
            self.customers.append({
                "id": row[0],
                "signup_date": datetime.strptime(row[1], '%Y-%m-%d %H:%M:%S')
            })
            
        print(f"Loaded {len(self.customers)} customers into memory.")

    def generate_orders_and_items(self, target_orders=30000):
        print(f"Generating approximately {target_orders} orders...")
        
        current_time = datetime.now()
        orders_generated = 0
        
        # To model Pareto principle: 20% of customers are power users who place 70% of repeat orders.
        # 50% of customers place only 1 order.
        # 30% of customers place 2-3 orders.
        # 20% of customers are repeat buyers (power users) placing 4 to 12 orders.
        
        random.shuffle(self.customers)
        num_customers = len(self.customers)
        
        customer_segments = {
            "single_buyers": self.customers[:int(num_customers * 0.50)],
            "casual_buyers": self.customers[int(num_customers * 0.50):int(num_customers * 0.80)],
            "power_buyers": self.customers[int(num_customers * 0.80):]
        }
        
        # Track orders per customer to assign churn properly later
        customer_last_order = {}
        
        orders_batch = []
        order_items_batch = []
        payments_batch = []
        reviews_batch = []
        
        # Payment options
        payment_methods = ['credit_card', 'paypal', 'bank_transfer', 'crypto', 'gift_card']
        payment_weights = [0.60, 0.25, 0.08, 0.04, 0.03]
        
        # Order status weights
        status_types = ['completed', 'shipped', 'processing', 'pending', 'cancelled', 'returned']
        status_weights = [0.91, 0.04, 0.02, 0.01, 0.015, 0.005]
        
        # Review content templates based on ratings
        review_templates = {
            5: ["Excellent product! Highly recommended.", "Exceeded my expectations. Will buy again.", "Super fast shipping and perfect quality.", "Absolutely love it, worth every penny!", "Works exactly as described. Great design."],
            4: ["Good quality, met my needs.", "Solid product. Decent value for money.", "Very satisfied with this purchase.", "Works well, although delivery was slightly delayed.", "Minor packaging issue but the product itself is fine."],
            3: ["Average product, does the job.", "It is okay, but I expected slightly better build quality.", "Decent, but overpriced.", "Just average. Nothing special.", "It works, but has some minor design flaws."],
            2: ["Disappointed. Product does not work as expected.", "Poor quality. Broke after a few days.", "Not worth the money. Would not recommend.", "Hard to use and came with scratches.", "Shipping was fast but product is subpar."],
            1: ["Terrible! Do not buy.", "Total waste of money. Broke instantly.", "Defective unit. Customer service was unhelpful.", "Extremely poor quality. Looks nothing like the picture.", "Arrived damaged and doesn't even turn on."]
        }
        
        for segment_name, cust_list in customer_segments.items():
            for cust in cust_list:
                signup_date = cust["signup_date"]
                
                # Determine how many orders this customer makes
                if segment_name == "single_buyers":
                    num_orders = 1
                elif segment_name == "casual_buyers":
                    num_orders = random.randint(2, 3)
                else:  # power_buyers
                    num_orders = random.randint(4, 12)
                
                last_date = signup_date
                for o_idx in range(num_orders):
                    # Orders are spaced out sequentially
                    days_gap = random.randint(3, 90) if o_idx > 0 else random.randint(0, 7)
                    order_date = last_date + timedelta(days=days_gap, hours=random.randint(0, 23), minutes=random.randint(0, 59))
                    
                    # Cannot order in the future
                    if order_date > current_time:
                        break
                    
                    last_date = order_date
                    orders_generated += 1
                    
                    # Apply seasonal adjustment to average order size (higher in Nov/Dec, lower in Jan)
                    month = order_date.month
                    if month in [11, 12]:  # Holiday season spikes
                        max_items = random.choices([1, 2, 3, 4, 5, 6, 7], weights=[0.2, 0.2, 0.2, 0.15, 0.1, 0.1, 0.05])[0]
                    elif month in [1, 2]:  # Post-holiday slump
                        max_items = random.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
                    else:
                        max_items = random.choices([1, 2, 3, 4, 5], weights=[0.4, 0.3, 0.15, 0.1, 0.05])[0]
                        
                    # Select items for the order
                    selected_prods = random.sample(self.products, k=min(max_items, len(self.products)))
                    
                    order_id_placeholder = len(orders_batch) + 1
                    order_total = 0.0
                    
                    # Generate items details
                    for prod in selected_prods:
                        qty = random.choices([1, 2, 3], weights=[0.85, 0.12, 0.03])[0]
                        price = prod["price"]
                        item_total = qty * price
                        order_total += item_total
                        
                        order_items_batch.append((
                            order_id_placeholder,  # We will map placeholders to actual DB IDs during batch inserting
                            prod["id"],
                            qty,
                            price
                        ))
                    
                    # Determine order status
                    status = random.choices(status_types, weights=status_weights)[0]
                    orders_batch.append((
                        cust["id"],
                        order_date.strftime('%Y-%m-%d %H:%M:%S'),
                        status,
                        round(order_total, 2)
                    ))
                    
                    # Record this order date as customer's last order date
                    customer_last_order[cust["id"]] = order_date
                    
                    # Generate payment for the order
                    payment_date = order_date + timedelta(minutes=random.randint(1, 30))
                    payment_method = random.choices(payment_methods, weights=payment_weights)[0]
                    
                    if status == 'cancelled':
                        payment_status = 'failed'
                    elif status == 'returned':
                        payment_status = 'refunded'
                    elif status == 'pending':
                        payment_status = 'pending'
                    else:
                        payment_status = 'success'
                        
                    payments_batch.append((
                        order_id_placeholder,  # mapped to order_id
                        payment_date.strftime('%Y-%m-%d %H:%M:%S'),
                        payment_method,
                        payment_status,
                        round(order_total, 2)
                    ))
                    
                    # Generate product review (12% chance for completed orders)
                    if status == 'completed' and random.random() < 0.12:
                        reviewed_prod = random.choice(selected_prods)
                        # Establish a realistic rating: some categories or products are naturally rated higher
                        # Sports/Books = high rating, Electronics = higher variance
                        prod_cat_id = reviewed_prod["category_id"]
                        
                        if prod_cat_id in [4, 6]:  # Books, Sports (usually rated higher)
                            rating = random.choices([1, 2, 3, 4, 5], weights=[0.02, 0.03, 0.10, 0.25, 0.60])[0]
                        elif prod_cat_id == 1:  # Electronics (higher defect rate/user error)
                            rating = random.choices([1, 2, 3, 4, 5], weights=[0.08, 0.10, 0.15, 0.32, 0.35])[0]
                        else:
                            rating = random.choices([1, 2, 3, 4, 5], weights=[0.04, 0.06, 0.12, 0.30, 0.48])[0]
                            
                        review_text = random.choice(review_templates[rating])
                        review_date = order_date + timedelta(days=random.randint(1, 14))
                        reviews_batch.append((
                            reviewed_prod["id"],
                            cust["id"],
                            rating,
                            review_text,
                            review_date.strftime('%Y-%m-%d %H:%M:%S')
                        ))
        
        # Batch insert orders
        print(f"Inserting {len(orders_batch)} orders into database...")
        self.cursor.executemany(
            """INSERT INTO orders (customer_id, order_date, status, total_amount)
               VALUES (?, ?, ?, ?);""",
            orders_batch
        )
        self.conn.commit()
        
        # Query the inserted orders to map placeholder index to actual inserted order IDs
        # Since orders are inserted in sequential order and SQLite AUTOINCREMENT behaves sequentially,
        # we can fetch them and map them. Or we can just insert them one by one, but batch is much faster.
        # Let's verify by fetching the minimum and maximum order_ids.
        self.cursor.execute("SELECT order_id FROM orders ORDER BY order_id ASC;")
        actual_order_ids = [r[0] for r in self.cursor.fetchall()]
        
        print("Mapping order line items and payments to database order IDs...")
        
        # Map placeholders (1-indexed index in orders_batch) to actual DB IDs
        mapped_order_items = []
        for item in order_items_batch:
            placeholder_id = item[0]
            actual_id = actual_order_ids[placeholder_id - 1]
            mapped_order_items.append((actual_id, item[1], item[2], item[3]))
            
        self.cursor.executemany(
            """INSERT INTO order_items (order_id, product_id, quantity, unit_price)
               VALUES (?, ?, ?, ?);""",
            mapped_order_items
        )
        
        mapped_payments = []
        for pay in payments_batch:
            placeholder_id = pay[0]
            actual_id = actual_order_ids[placeholder_id - 1]
            mapped_payments.append((actual_id, pay[1], pay[2], pay[3], pay[4]))
            
        self.cursor.executemany(
            """INSERT INTO payments (order_id, payment_date, payment_method, payment_status, amount)
               VALUES (?, ?, ?, ?, ?);""",
            mapped_payments
        )
        
        # Insert reviews
        print(f"Inserting {len(reviews_batch)} reviews...")
        self.cursor.executemany(
            """INSERT INTO reviews (product_id, customer_id, rating, review_text, review_date)
               VALUES (?, ?, ?, ?, ?);""",
            reviews_batch
        )
        self.conn.commit()
        
        # Recalculate customer churn status
        # Def: Customer signed up at least 180 days ago, AND they haven't placed an order in the last 120 days.
        print("Calculating and updating customer churn status...")
        churn_count = 0
        update_churn_batch = []
        
        for cust in self.customers:
            cust_id = cust["id"]
            signup_date = cust["signup_date"]
            last_order_date = customer_last_order.get(cust_id, signup_date)
            
            days_since_signup = (current_time - signup_date).days
            days_since_last_order = (current_time - last_order_date).days
            
            # If signed up at least 6 months ago AND inactive for 4+ months
            if days_since_signup >= 180 and days_since_last_order >= 120:
                churned = 1
                churn_count += 1
            else:
                churned = 0
                
            update_churn_batch.append((churned, cust_id))
            
        self.cursor.executemany(
            "UPDATE customers SET churned = ? WHERE customer_id = ?;",
            update_churn_batch
        )
        self.conn.commit()
        
        print(f"Database generation complete! Total orders: {len(orders_batch)}. Churned customers: {churn_count} ({round(churn_count/len(self.customers)*100, 2)}%).")

    def close(self):
        if self.conn:
            self.conn.close()

if __name__ == "__main__":
    db = "ecommerce.db"
    schema = "schema.sql"
    
    # Run from the correct workspace folder
    generator = ECommerceDataGenerator(db_path=db, schema_path=schema)
    generator.connect_db()
    generator.initialize_schema()
    generator.generate_categories()
    generator.generate_products()
    generator.generate_customers(count=8000)
    generator.generate_orders_and_items(target_orders=30000)
    generator.close()
    print("Success!")
