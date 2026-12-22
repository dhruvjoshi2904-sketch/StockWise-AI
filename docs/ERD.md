# StockWise AI - Entity Relationship Diagram

This diagram shows the relationships between the six main database tables.

```mermaid
erDiagram
    CATEGORIES ||--o{ PRODUCTS : categorizes
    PRODUCTS ||--o{ SUPPLIER_PRODUCTS : supplied_by
    SUPPLIERS ||--o{ SUPPLIER_PRODUCTS : provides
    SUPPLIER_PRODUCTS ||--o{ INVENTORY_BATCHES : creates
    INVENTORY_BATCHES ||--o{ STOCK_MOVEMENTS : records

    CATEGORIES {
        int category_id PK
        varchar category_name
        text description
    }

    SUPPLIERS {
        int supplier_id PK
        varchar supplier_name
        varchar email
        varchar phone
        text address
    }

    PRODUCTS {
        int product_id PK
        int category_id FK
        varchar product_name
        varchar sku
        decimal selling_price
        int minimum_stock
        timestamp created_at
    }

    SUPPLIER_PRODUCTS {
        int supplier_id PK, FK
        int product_id PK, FK
        decimal purchase_price
    }

    INVENTORY_BATCHES {
        int batch_id PK
        int product_id FK
        int supplier_id FK
        varchar batch_code
        date expiry_date
        int quantity_on_hand
        decimal unit_cost
        timestamp received_at
    }

    STOCK_MOVEMENTS {
        int movement_id PK
        int batch_id FK
        varchar movement_type
        int quantity
        text notes
        timestamp created_at
    }
```

## Table Relationships

1. One category can contain multiple products.
2. One product can be supplied by multiple suppliers.
3. One supplier can provide multiple products.
4. A supplier-product combination can have multiple inventory batches.
5. One inventory batch can have multiple stock movements.

## Database Automation

The database uses a trigger named `trg_update_inventory` and function named `update_inventory_after_movement()`.

- RECEIVE increases stock.
- SELL decreases stock.
- WASTE decreases stock.
- Insufficient stock prevents a sale or waste transaction.