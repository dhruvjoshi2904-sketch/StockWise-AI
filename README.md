**# StockWise AI – Smart Inventory and Expiry Management System**



**## 1. Project Overview**



StockWise AI is a smart inventory management system designed to help businesses manage products, suppliers, stock quantities, sales, waste, and product expiry dates.



The application provides a centralized dashboard with inventory analytics, stock monitoring, expiry alerts, and AI-assisted inventory insights.



**## 2. Objectives**



\- Simplify inventory management.

\- Monitor available stock quantities.

\- Track incoming stock from suppliers.

\- Record sales and wasted products.

\- Identify low-stock products.

\- Monitor expired and upcoming-expiry products.

\- Provide useful inventory reports and insights.



**## 3. Technologies Used**



| Technology | Purpose |

|---|---|

| Python | Application development |

| Streamlit | User interface |

| PostgreSQL | Database management |

| Psycopg | PostgreSQL connectivity |

| Pandas | Data processing |

| Plotly | Interactive charts |

| python-dotenv | Environment configuration |



**## 4. Main Features**



\### Dashboard

\- Total product count

\- Total stock quantity

\- Low-stock monitoring

\- Inventory valuation

\- Inventory charts



\### Product Management

\- Add new products

\- Assign product categories

\- Manage selling prices and minimum stock levels



\### Stock Receiving

\- Select products and suppliers

\- Register batch codes

\- Enter received quantities and purchase costs

\- Record expiry dates



\### Sales and Waste Management

\- Record product sales

\- Record wasted stock

\- Automatically update inventory quantities

\- Maintain stock movement records



\### Expiry Management

\- Identify expired products

\- Monitor upcoming expiry dates

\- Review affected stock batches



\### Reports and Insights

\- Inventory valuation reports

\- Stock distribution charts

\- Recent stock movements

\- AI-assisted inventory suggestions



**## 5. Database Design**



The PostgreSQL database includes the following main tables:



\- categories

\- suppliers

\- products

\- supplier\_products

\- inventory\_batches

\- stock\_movements



The database also uses relationships, constraints, views, and triggers to maintain inventory consistency.



**## 6. Project Structure**



```text

StockWise-AI/

│

├── app.py

├── seed\_demo.py

├── requirements.txt

├── README.md

│

├── backend/

│   ├── \_\_init\_\_.py

│   ├── db.py

│   └── inventory.py

│

└── database/

&#x20;   └── schema.sql

```



**## 7. Installation and Setup**



\### Requirements



\- Python

\- PostgreSQL

\- Git



**### Step 1: Clone the repository**



```bash

git clone https://github.com/dhruvjoshi2904-sketch/StockWise-AI.git

cd StockWise-AI

```



**### Step 2: Create a virtual environment**



```bash

python -m venv .venv

```



Activate it on Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



**### Step 3: Install dependencies**



```bash

pip install -r requirements.txt

```



**### Step 4: Create the PostgreSQL database**



Create a database named:



```sql

CREATE DATABASE stockwise\_db;

```



Apply the database schema to the newly created database using:



```powershell

psql -U postgres -d stockwise\_db -f database/schema.sql

```



**### Step 5: Configure environment variables**



Create a `.env` file in the project root:



```env

DATABASE\_URL=postgresql://postgres:YOUR\_PASSWORD@localhost:5432/stockwise\_db

```



Replace `YOUR\_PASSWORD` with your PostgreSQL password.



Never upload your `.env` file or database credentials to GitHub.



**### Step 6: Populate demo data**



```bash

python seed\_demo.py

```



**### Step 7: Run the application**



```bash

python -m streamlit run app.py

```



The application will open in your browser.



**## 8. Repository**



GitHub: https://github.com/dhruvjoshi2904-sketch/StockWise-AI



**## 9. Academic Project**



\*\*Project Name:\*\* StockWise AI – Smart Inventory and Expiry Management System



\*\*Student:\*\* Dhruv Dharmendra Joshi



\*\*Programme:\*\* MSc Data Science



\*\*Institution:\*\* Schiller International University



\---



This project was developed for academic purposes to demonstrate database management, Python application development, inventory tracking, and data visualization.

