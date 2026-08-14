# Power BI Dashboard Setup

## 1. Export data

Start the application, then open:

- http://localhost:5000/api/export/customers.csv
- http://localhost:5000/api/export/interactions.csv

Save the files locally.

## 2. Import

In Power BI Desktop:
1. Home → Get Data → Text/CSV
2. Import customers.csv
3. Import interactions.csv

## 3. Relationship

Create:

`customers[id]` 1 → * `interactions[customer_id]`

## 4. Recommended measures

### Total Customers
```DAX
Total Customers = DISTINCTCOUNT(customers[id])
```

### Total Interactions
```DAX
Total Interactions = COUNTROWS(interactions)
```

### Total Revenue
```DAX
Total Revenue = SUM(interactions[amount])
```

### Average Interaction Value
```DAX
Average Interaction Value =
DIVIDE([Total Revenue], [Total Interactions])
```

### Positive Sentiment %
```DAX
Positive Sentiment % =
DIVIDE(
    CALCULATE(
        COUNTROWS(interactions),
        interactions[sentiment] = "Positive"
    ),
    COUNTROWS(interactions)
)
```

## 5. Dashboard visuals

Executive Overview:
- KPI cards: customers, interactions, revenue, positive sentiment
- Revenue by city
- Customers by segment
- Interactions by channel

Customer Analytics:
- Segment distribution
- Average revenue by segment
- Customer count by city
- Interaction frequency

Interaction Analytics:
- Interaction type
- Channel
- Sentiment
- Product performance

## 6. Portfolio enhancement

Take screenshots of the Power BI report and include them in the GitHub README.
