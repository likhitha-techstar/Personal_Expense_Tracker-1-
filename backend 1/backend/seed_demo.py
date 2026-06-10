"""
seed_demo.py  —  Run from the backend/ folder:
    py seed_demo.py

Creates demo user (or reuses existing) and seeds all demo data.
Login credentials:
    Email:    demo@techstar.com
    Password: Demo@1234
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.user     import User
from app.models.category import Category
from app.models.expense  import Expense
from app.models.budget   import Budget
from app.auth            import hash_password
from datetime import date

db = SessionLocal()

# ── 1. Create demo user ──────────────────────────────────────────
EMAIL    = "demo@techstar.com"
PASSWORD = "Demo@1234"
NAME     = "Demo User"

user = db.query(User).filter(User.email == EMAIL).first()
if user:
    print(f"✅ Demo user already exists (id={user.id}), re-seeding data...")
    # Clear old data for clean re-seed
    db.query(Expense).filter(Expense.user_id == user.id).delete()
    db.query(Budget).filter(Budget.user_id == user.id).delete()
    db.query(Category).filter(Category.user_id == user.id).delete()
    db.commit()
else:
    user = User(name=NAME, email=EMAIL, password=hash_password(PASSWORD))
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"✅ Demo user created (id={user.id})")

# ── 2. Seed categories ───────────────────────────────────────────
CATS = [
    {"name": "Food & Dining",  "color": "#ff6a9b", "icon": "🍔"},
    {"name": "Transport",      "color": "#7c6aff", "icon": "🚗"},
    {"name": "Shopping",       "color": "#ffb347", "icon": "🛍️"},
    {"name": "Utilities",      "color": "#2ecc8a", "icon": "💡"},
    {"name": "Entertainment",  "color": "#00bcd4", "icon": "🎬"},
    {"name": "Health",         "color": "#ff5c7a", "icon": "💊"},
    {"name": "Salary",         "color": "#22c55e", "icon": "💰"},
    {"name": "Freelance",      "color": "#a78bfa", "icon": "💻"},
    {"name": "Housing",        "color": "#f59e0b", "icon": "🏠"},
    {"name": "Other",          "color": "#64748b", "icon": "🏷️"},
]
cat_objs = {}
for c in CATS:
    obj = Category(user_id=user.id, **c)
    db.add(obj)
    db.flush()
    cat_objs[c["name"]] = obj
db.commit()
print(f"✅ {len(CATS)} categories created")

# ── 3. Seed transactions ─────────────────────────────────────────
TXNS = [
    ("Monthly Salary",    55000, "income",  "2026-06-01", "Salary",       "June salary"),
    ("House Rent",        10000, "expense", "2026-06-02", "Housing",      "June rent"),
    ("Grocery Shopping",   3200, "expense", "2026-06-03", "Food & Dining","BigBazaar"),
    ("Ola Cab",             450, "expense", "2026-06-04", "Transport",    "Office commute"),
    ("Netflix",             649, "expense", "2026-06-05", "Entertainment","Monthly subscription"),
    ("Electricity Bill",   1800, "expense", "2026-06-06", "Utilities",    "TSPDCL"),
    ("Amazon Order",       2499, "expense", "2026-06-07", "Shopping",     "Shoes"),
    ("Doctor Visit",        800, "expense", "2026-06-08", "Health",       "Routine checkup"),
    ("Freelance Project",  12000,"income",  "2026-06-10", "Freelance",    "Web project"),
    ("Restaurant Dinner",  1850, "expense", "2026-06-11", "Food & Dining","Family dinner"),
    ("Swiggy Orders",      1200, "expense", "2026-06-13", "Food & Dining","Multiple orders"),
    ("Mobile Recharge",     399, "expense", "2026-06-14", "Utilities",    "Jio plan"),
    ("Gym Membership",     1500, "expense", "2026-06-15", "Health",       "Monthly fee"),
    ("Books",               850, "expense", "2026-06-16", "Shopping",     "Tech books"),
    ("Side Gig Payment",   8000, "income",  "2026-06-18", "Freelance",    "App design"),
    ("Fuel",               2000, "expense", "2026-06-19", "Transport",    "Petrol"),
    ("Internet Bill",       999, "expense", "2026-06-20", "Utilities",    "Broadband"),
    ("Movie Tickets",       600, "expense", "2026-06-21", "Entertainment","Weekend outing"),
    ("Clothing",           3500, "expense", "2026-06-22", "Shopping",     "New wardrobe"),
    ("Medical Pharmacy",    650, "expense", "2026-06-24", "Health",       "Medicines"),
 
    ("May Salary",        52000, "income",  "2026-05-01", "Salary",       "May salary"),
    ("May Rent",          10000, "expense", "2026-05-02", "Housing",      "May rent"),
    ("May Groceries",      2800, "expense", "2026-05-05", "Food & Dining","Grocery"),
    ("May Transport",      1800, "expense", "2026-05-10", "Transport",    "Commute"),
    ("May Utilities",      2200, "expense", "2026-05-15", "Utilities",    "Bills"),
    ("Apr Salary",        50000, "income",  "2026-04-01", "Salary",       "April salary"),
    ("Apr Rent",          10000, "expense", "2026-04-02", "Housing",      "April rent"),
    ("Apr Groceries",      3000, "expense", "2026-04-06", "Food & Dining","Grocery"),
    ("Mar Salary",        48000, "income",  "2026-03-01", "Salary",       "March salary"),
    ("Mar Rent",          10000, "expense", "2026-03-02", "Housing",      "March rent"),
]

for title, amount, etype, dt, cat_name, note in TXNS:
    cat = cat_objs.get(cat_name)
    db.add(Expense(
        user_id=user.id,
        title=title,
        amount=amount,
        type=etype,
        date=date.fromisoformat(dt),
        category_id=cat.id if cat else None,
        note=note,
    ))
db.commit()
print(f"✅ {len(TXNS)} transactions seeded")

# ── 4. Seed budgets ──────────────────────────────────────────────
BUDGETS = [
    ("Food & Dining",  10000, 6, 2026),
    ("Transport",       5000, 6, 2026),
    ("Shopping",        5000, 6, 2026),
    ("Utilities",       4000, 6, 2026),
    ("Health",          3000, 6, 2026),
    ("Entertainment",   2000, 6, 2026),
]
for cat_name, amount, month, year in BUDGETS:
    cat = cat_objs.get(cat_name)
    if cat:
        db.add(Budget(user_id=user.id, category_id=cat.id, amount=amount, month=month, year=year))
db.commit()
print(f"✅ {len(BUDGETS)} budgets seeded")

db.close()
print("\n🎉 Done! Login with:")
print(f"   Email:    {EMAIL}")
print(f"   Password: {PASSWORD}")