# DAKA Warehouse Inventory Database — IE 6700 (M5)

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
3. Open `notebooks/M5_Latin_Power.ipynb`, then **Restart & Run All**.
   Type your MySQL password when it asks.

Optional: to make `daka_data.sql` again, run `pip install faker`,
then `python scripts/generate_daka_data.py`.

## What are the results?
See `outputs/M5_Latin_Power.html` (the notebook, already run).
It has 4 queries, 3 charts (horizontal bar, scatter, column) and the business-rule
test: one allowed call, one refused call, and a query that confirms the result.

## Folder structure
```
IE6700-DAKA-M5/
├── docs/
│   ├── M4.drawio                        # M4: EER and UML diagrams
│   └── M4_Logical_Model_LatinPower.pdf  # M4 report
├── notebooks/
│   └── M5_Latin_Power.ipynb             # M5: the Python application
├── outputs/
│   └── M5_Latin_Power.html              # HTML export of the executed notebook
├── scripts/
│   └── generate_daka_data.py            # makes daka_data.sql (seed 42)
├── sql/
│   ├── checks.sql                       # M4: constraint tests and data checks
│   ├── daka_data.sql                    # loads the data
│   ├── queries.sql                      # M4: queries Q1-Q6
│   └── schema.sql                       # creates the Daka database
├── .gitignore
├── README.md
└── requirements.txt
```
