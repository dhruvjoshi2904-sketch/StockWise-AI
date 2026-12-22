
# StockWise AI - Smart Inventory and Expiry Management System

## 1. Project Overview

StockWise AI is a smart inventory management system developed to help businesses manage products, suppliers, stock quantities, sales, waste, and product expiry dates.

The application provides a centralized dashboard with inventory analytics, stock monitoring, expiry alerts, and AI-assisted inventory insights.

## 2. Project Objectives

- Simplify inventory management.
- Monitor available stock quantities.
- Track incoming stock from suppliers.
- Record sales and wasted products.
- Identify low-stock products.
- Monitor expired and upcoming-expiry products.
- Generate inventory reports and insights.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | User interface |
| PostgreSQL | Database management |
| Psycopg | Database connectivity |
| Pandas | Data processing |
| Plotly | Interactive charts |
| Python-dotenv | Environment configuration |

## 4. Main Features

### Dashboard
- Total products and stock quantity.
- Low-stock monitoring.
- Inventory valuation.
- Interactive inventory charts.

### Product Management
- Add new products.
- Assign product categories.
- Manage selling prices and minimum stock levels.

### Stock Receiving
- Select products and suppliers.
- Register batch codes.
- Record quantities and purchase costs.
- Track product expiry dates.

### Sales and Waste Management
- Record product sales.
- Record wasted stock.
- Automatically update inventory quantities.
- Maintain stock movement history.

### Expiry Management
- Identify expired products.
- Monitor upcoming expiry dates.
- Review affected stock batches.

### Reports and Insights
- Inventory valuation reports.
- Stock distribution charts.
- Recent stock movements.
- Rule-based AI-assisted inventory suggestions.

## 5. Database Design

The PostgreSQL database includes six main tables:

- categories
- suppliers
- products
- supplier_products
- inventory_batches
- stock_movements

The database uses primary keys, foreign keys, constraints, views, and triggers to maintain data integrity and update inventory quantities.

## 6. Project Structure

```text
StockWise-AI/
├── app.py
├── seed_demo.py
├── requirements.txt
├── README.md
├── backend/
│   ├── __init__.py
│   ├── db.py
│   └── inventory.py
└── database/
    └── schema.sql
```

## 7. Installation and Setup

### Requirements
- Python
- PostgreSQL
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/dhruvjoshi2904-sketch/StockWise-AI.git
cd StockWise-AI
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create the database

Create a PostgreSQL database named `stockwise_db`, then apply the schema:

```powershell
psql -U postgres -d stockwise_db -f database/schema.sql
```

### Step 5: Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/stockwise_db
```

Replace `YOUR_PASSWORD` with your PostgreSQL password.

Never upload `.env` or database credentials to GitHub.

### Step 6: Populate demo data

```bash
python seed_demo.py
```

### Step 7: Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 8. GitHub Repository

https://github.com/dhruvjoshi2904-sketch/StockWise-AI

## 9. Academic Project Information

**Project:** StockWise AI - Smart Inventory and Expiry Management System

**Student:** Dhruv Dharmendra Joshi

**Programme:** MSc Data Science

**Institution:** Schiller International University

Developed for academic purposes to demonstrate database management, Python application development, inventory tracking, and data visualization.
