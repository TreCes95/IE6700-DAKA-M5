# DAKA Warehouse Inventory Database — IE 6700 (Final Project)

**Group Latin_Power:** Juan Pablo Beltran B. and Julio Cesar Trejo Vazquez
**Course:** IE 6700 Data Management for Analytics, Northeastern University, Fall 2026

## What is this?
A MySQL database for DAKA, a chemical distributor with five warehouses in Canada
(Burnaby, Calgary, Mississauga, Montreal, Halifax), and a Python notebook that:
- connects to the database (the password is typed when the notebook runs, never saved),
- runs SQL queries and turns the results into charts,
- enforces one business rule in Python before writing to the database
  (R1: a batch never ships more than it received; Cancelled dispatches do not count).

## What data does it use?
Synthetic data made with Python and Faker (seed 42), saved in `sql/daka_data.sql`.
11 tables, for example 2,500 batches, 1,000 product receipts, 1,200 dispatches
and 2,980 dispatch lines. The data has 3 imperfections on purpose
(see `sql/checks.sql` and the M4 report).

## How do I run it?
1. In MySQL, run `sql/schema.sql`, then `sql/daka_data.sql`.
2. In a terminal, in this folder:
   ```
   pip install -r requirements.txt
   ```
3. Open `notebooks/M5_Latin_Power_v2.ipynb` (the final version), then **Restart & Run All**.
   Type your MySQL password when it asks.

Optional: to make `daka_data.sql` again, run `pip install faker`,
then `python scripts/generate_daka_data.py`.

## What are the results?
See `outputs/M5_Latin_Power_v2.html` (the final notebook, already run).
It has 4 queries (two of them take values from Python as parameters), 4 charts
(100% stacked horizontal bar, grouped column, horizontal bar, scatter) and the
business-rule test: one allowed call, one refused call, and a query that confirms the result.
`notebooks/M5_Latin_Power.ipynb` and its HTML are the earlier version, kept for reference.

## NoSQL (MongoDB)
Part of the design is also in MongoDB Atlas, database `daka`: 3 collections
(`warehouses` with storage locations embedded, `products`, `batches` with references).
In MongoDB Compass (mongosh tab), run `nosql/insert_data.js`, then the queries in `nosql/queries.js`.

## Defense
`sql/defense_queries.sql` has the 10 queries for the MySQL Workbench demo
(simple, inner and outer join, nested, correlated, NOT EXISTS, ALL, UNION,
subquery in SELECT and in FROM).

## Final report
`reports/report.docx`

## Folder structure
```
IE6700-DAKA-M5/
├── docs/
│   ├── M4.drawio                        # M4: EER and UML diagrams
│   ├── M4_Logical_Model_LatinPower.pdf  # M4 report
│   └── Guía paso a paso queries de la defensa (DAKA).pdf  # study guide for the defense queries
├── nosql/
│   ├── insert_data.js                   # MongoDB: creates the 3 collections
│   └── queries.js                       # MongoDB: the 3 queries
├── notebooks/
│   ├── M5_Latin_Power.ipynb             # M5: earlier version
│   └── M5_Latin_Power_v2.ipynb          # M5: final Python application
├── outputs/
│   ├── M5_Latin_Power.html              # HTML export of the earlier notebook
│   └── M5_Latin_Power_v2.html           # HTML export of the final notebook
├── reports/
│   └── report.docx                      # final report
├── scripts/
│   └── generate_daka_data.py            # makes daka_data.sql (seed 42)
├── sql/
│   ├── checks.sql                       # M4: constraint tests and data checks
│   ├── daka_data.sql                    # loads the data
│   ├── defense_queries.sql              # defense: 10 queries for MySQL Workbench
│   ├── queries.sql                      # M4: queries Q1-Q6
│   └── schema.sql                       # creates the Daka database
├── .gitignore
├── README.md
└── requirements.txt
```
