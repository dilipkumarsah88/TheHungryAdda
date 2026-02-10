from app import app, db, User, MenuItem
from werkzeug.security import generate_password_hash

def seed_data():
    with app.app_context():
        # 1. Clear existing data to avoid duplicates
        db.drop_all()
        db.create_all()

        # 2. Create an Admin User
        admin = User(
            username='admin', 
            email='admin@hungryadda.com', 
            password=generate_password_hash('admin123'),
            is_admin=True
        )
        
        # 3. Create a Normal Customer
        customer = User(
            username='jayesh', 
            email='jayesh@gmail.com', 
            password=generate_password_hash('password123')
        )

        db.session.add(admin)
        db.session.add(customer)

        # 4. Create Realistic Menu Items
        menu_items = [
            # --- STARTERS ---
            MenuItem(name="Chicken Steam Momo", price=250.00, category="Starters", description="Juicy minced chicken wrapped in thin flour dough, served with spicy tomato achar."),
            MenuItem(name="Crispy Corn", price=300.00, category="Starters", description="Sweet corn kernels deep fried and tossed with onions, peppers, and schezwan sauce."),
            MenuItem(name="Chicken Chilli", price=450.00, category="Starters", description="Boneless chicken tossed in soy sauce, chili paste, and bell peppers."),
            
            # --- MAIN COURSE ---
            MenuItem(name="The Adda Special Burger", price=550.00, category="Mains", description="Double grilled patty, melted cheese, fried egg, and caramelized onions served with fries."),
            MenuItem(name="Chicken Biryani", price=600.00, category="Mains", description="Aromatic basmati rice cooked with tender chicken pieces and traditional spices."),
            MenuItem(name="Mix Chowmein", price=350.00, category="Mains", description="Stir-fried noodles with chicken, egg, and fresh seasonal vegetables."),
            
            # --- BEVERAGES ---
            MenuItem(name="Cappuccino", price=220.00, category="Beverages", description="Rich espresso with steamed milk and a deep layer of foam."),
            MenuItem(name="Mint Lemonade", price=180.00, category="Beverages", description="Fresh lemon juice blended with mint leaves and ice. Very refreshing!"),
            MenuItem(name="Oreo Shake", price=280.00, category="Beverages", description="Thick milkshake blended with Oreo cookies and topped with whipped cream."),
            
            # --- DESSERTS ---
            MenuItem(name="Sizzling Brownie", price=400.00, category="Desserts", description="Hot chocolate brownie served on a sizzler plate with vanilla ice cream and chocolate sauce.")
        ]

        db.session.add_all(menu_items)
        db.session.commit()
        
        print("---------------------------------------------------------")
        print("SUCCESS: Database populated with realistic data!")
        print("Admin Login -> Email: admin@hungryadda.com | Pass: admin123")
        print("---------------------------------------------------------")

if __name__ == "__main__":
    seed_data()