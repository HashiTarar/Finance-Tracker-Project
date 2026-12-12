# Expense Tracker entity-relationship diagram

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_EXPENSES : "transaction_date"
    DIM_DATE ||--o{ FACT_MONTHLY_BUDGETS : "month_start"
    DIM_CATEGORY ||--o{ FACT_EXPENSES : categorizes
    DIM_CATEGORY ||--o{ FACT_MONTHLY_BUDGETS : allocates
    DIM_PAYMENT_METHOD ||--o{ FACT_EXPENSES : uses
    DIM_DATE {
      DATE date_key PK
      DATE month_start
      INTEGER year
      INTEGER month_number
    }
    DIM_CATEGORY {
      VARCHAR category PK
    }
    DIM_PAYMENT_METHOD {
      VARCHAR payment_method PK
    }
    FACT_EXPENSES {
      INTEGER transaction_id PK
      DATE transaction_date FK
      VARCHAR category FK
      VARCHAR payment_method FK
      DECIMAL amount
      VARCHAR transaction_type
    }
    FACT_MONTHLY_BUDGETS {
      INTEGER budget_id PK
      DATE month_start FK
      VARCHAR category FK
      DECIMAL budget_amount
    }
```

Expense grain: exactly one accepted transaction per `transaction_id`. Budget grain: exactly one `month_start` and `category` pair. Do **not** directly join fact to fact: aggregate each fact to its compatible grain using the dimension tables.
