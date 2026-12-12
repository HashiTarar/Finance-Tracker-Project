# Star schema design

```mermaid
flowchart TB
 D[DIM_DATE] --> E[FACT_EXPENSES]
 C[DIM_CATEGORY] --> E
 P[DIM_PAYMENT_METHOD] --> E
 D --> B[FACT_MONTHLY_BUDGETS]
 C --> B
```

## Relationships
DIM_DATE.date_key → FACT_EXPENSES.transaction_date (1:N); DIM_DATE.date_key → FACT_MONTHLY_BUDGETS.month_start (1:N); DIM_CATEGORY.category → both fact tables (1:N); DIM_PAYMENT_METHOD.payment_method → FACT_EXPENSES (1:N).

## Modelling note
Payment method applies only to expenses. A filter on a payment method must not reduce a monthly budget unless explicitly designed to do so. Both facts join date at different grains; for Power BI use the month-start path specified in the data model setup.
