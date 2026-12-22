\# StockWise AI - Software Testing Documentation



\## 1. Introduction



This document describes the testing activities performed for the StockWise AI inventory management system.



The purpose of testing is to verify that the application functions correctly, database operations work as expected, and inventory quantities remain accurate.



\## 2. Testing Environment



| Component | Technology |

|---|---|

| Operating System | Windows |

| Programming Language | Python |

| User Interface | Streamlit |

| Database | PostgreSQL |

| Database Connector | Psycopg |

| Testing Environment | Local development environment |



\## 3. Functional Testing



| Test ID | Feature | Expected Result |

|---|---|---|

| TC01 | Database connection | Application connects to PostgreSQL successfully. |

| TC02 | Dashboard | Displays inventory statistics and charts. |

| TC03 | Product management | New products can be added. |

| TC04 | Stock receiving | New inventory batches are recorded. |

| TC05 | Inventory update | Received quantities increase available stock. |

| TC06 | Sales management | Selling products reduces stock. |

| TC07 | Waste management | Wasted quantities reduce stock. |

| TC08 | Expiry management | Expired and upcoming-expiry batches can be identified. |

| TC09 | Reports and insights | Inventory reports and suggestions are displayed. |

| TC10 | Stock validation | Transactions cannot reduce stock below zero. |



\## 4. Tests Performed



The following operations were performed during application testing:



\- PostgreSQL database connection was verified.

\- Dashboard statistics were displayed.

\- A test product was created successfully.

\- Multiple inventory batches were added.

\- Received quantities were reflected in inventory.

\- A sales transaction was recorded successfully.

\- Inventory quantities were updated after the sales transaction.



Waste transactions and expiry alerts were subsequently tested successfully. Stock validation still requires additional testing.

\## 5. Database Testing



The database was checked for:



\- Six main database tables.

\- Primary key and foreign key relationships.

\- Unique constraints.

\- Quantity validation constraints.

\- Inventory update trigger.

\- Low-stock reporting view.

\- Expiry alert reporting view.



\## 6. Conclusion



The application has been developed with inventory management, supplier management, batch tracking, stock movement recording, expiry monitoring, and reporting functionality.



Initial functional checks confirmed that the database connection, product creation, stock receiving, and sales operations work in the local development environment.



Further testing is required to verify all remaining scenarios before final submission.

