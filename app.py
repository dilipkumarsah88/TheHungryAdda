from flask import Flask, render_template, url_for, flash, redirect, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, current_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- MODELS (Database Tables) [cite: 107, 131] ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    orders = db.relationship('Order', backref='customer', lazy=True)

class MenuItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    item_name = db.Column(db.String(100), nullable=False) # Simplified for demo
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROUTES (URLs) [cite: 127] ---

@app.route("/")
@app.route("/home")
def home():
    return render_template('index.html')

@app.route("/menu")
def menu():
    items = MenuItem.query.all() # READ operation
    return render_template('menu.html', items=items)

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    if request.method == 'POST':
        hashed_password = generate_password_hash(request.form.get('password'))
        user = User(username=request.form.get('username'), email=request.form.get('email'), password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('Account created! You can now login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form.get('email')).first()
        if user and check_password_hash(user.password, request.form.get('password')):
            login_user(user)
            return redirect(url_for('dashboard')) if user.is_admin else redirect(url_for('menu'))
        else:
            flash('Login Unsuccessful. Please check email and password', 'danger')
    return render_template('login.html')

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('home'))

# --- CRUD OPERATIONS (Admin Only) [cite: 129] ---
@app.route("/dashboard", methods=['GET', 'POST'])
@login_required
def dashboard():
    if not current_user.is_admin:
        return redirect(url_for('home'))
    
    if request.method == 'POST': # CREATE Operation
        name = request.form.get('name')
        price = request.form.get('price')
        category = request.form.get('category')
        new_item = MenuItem(name=name, price=price, category=category)
        db.session.add(new_item)
        db.session.commit()
        flash('Menu Item Added!', 'success')
    
    items = MenuItem.query.all()
    return render_template('dashboard.html', items=items)

@app.route("/delete/<int:id>")
@login_required
def delete_item(id):
    if not current_user.is_admin:
        return redirect(url_for('home'))
    item = MenuItem.query.get_or_404(id)
    db.session.delete(item) # DELETE Operation
    db.session.commit()
    flash('Item Deleted!', 'success')
    return redirect(url_for('dashboard'))

# --- NEW ROUTE: Edit Menu Item (The 'U' in CRUD) ---
@app.route("/edit/<int:id>", methods=['GET', 'POST'])
@login_required
def edit_item(id):
    # Security check: Only Admin can edit
    if not current_user.is_admin:
        flash('Access Denied', 'danger')
        return redirect(url_for('home'))
    
    # Get the item from DB
    item = MenuItem.query.get_or_404(id)
    
    if request.method == 'POST':
        # Update the item with new form data
        item.name = request.form.get('name')
        item.price = float(request.form.get('price'))
        item.category = request.form.get('category')
        item.description = request.form.get('description')
        
        db.session.commit()
        flash('Menu Item Updated Successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    # Show the edit form with existing data
    return render_template('edit_item.html', item=item)
# --- NEW ROUTE 1: Contact Page (The 5th Page) ---
@app.route("/contact", methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        # In a real app, you'd send an email here.
        # For this assignment, we just flash a success message.
        flash('Message sent! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')

# --- NEW ROUTE 2: Place an Order (Uses the 3rd Table) ---
@app.route("/order/<int:item_id>")
@login_required
def order_item(item_id):
    item = MenuItem.query.get_or_404(item_id)
    # Create a new Order record
    new_order = Order(item_name=item.name, user_id=current_user.id)
    db.session.add(new_order)
    db.session.commit()
    flash(f'Order placed for {item.name}! Track it in "My Orders".', 'success')
    return redirect(url_for('my_orders'))

# --- NEW ROUTE 3: View My Orders (The 6th Page!) ---
@app.route("/my_orders")
@login_required
def my_orders():
    # Fetch orders only for the current logged-in user
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.date_posted.desc()).all()
    return render_template('orders.html', orders=orders)
# Create DB on run
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)