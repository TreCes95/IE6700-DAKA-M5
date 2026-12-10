#!/usr/bin/env python3
"""
Daka fake-data generator.

How to use:
    pip install faker
    python generate_daka_data.py

Result:
    daka_data.sql  ->  run it in MySQL on the EMPTY Daka tables.

Same seed = same data on every run.
"""

import random
from datetime import date, timedelta

from faker import Faker

# =====================================================================
# SETTINGS (change these)
# =====================================================================
SEED = 42
START_DATE = date(2024, 11, 27)
END_DATE = date(2026, 11, 27)
OUTPUT_FILE = "daka_data.sql"
ROWS_PER_INSERT = 500

N_WAREHOUSES = 5
LOCATIONS_PER_WAREHOUSE = 8      # at least 4 (one of each special storage type)
N_SUPPLIERS = 100
N_SUPPLIER_PHONES = 150          # each supplier gets 1 or 2
N_PRODUCTS = 300
PERISHABLE_SHARE = 0.30          # share of products with a shelfLifeDays value
N_SUPPLIES = 600
N_EMPLOYEES = 120                # at least 3 per warehouse
N_RECEIPTS = 1000
N_BATCHES = 2500                 # at least 1 per receipt
N_DISPATCHES = 1200
N_DISPATCH_DETAILS = 3000        # at least 1 per dispatch

# =====================================================================
# SEEDS (makes every run identical)
# =====================================================================
random.seed(SEED)
Faker.seed(SEED)
fake = Faker("en_CA")

assert LOCATIONS_PER_WAREHOUSE >= 4, "Need at least 4 locations per warehouse"
assert N_EMPLOYEES >= 3 * N_WAREHOUSES, "Need at least 3 employees per warehouse"


# =====================================================================
# DOMAIN DATA (what makes the products sound real)
# =====================================================================

# Product storage condition -> storage types where it may be kept
CONDITION_TO_TYPES = {
    "Ambient 15-25C, keep dry":       ["Ambient Rack", "Bulk Floor"],
    "Refrigerated 2-8C":              ["Refrigerated"],
    "Protect from freezing, 5-30C":   ["Climate Controlled"],
    "Flammable, keep away from heat": ["Flammables Cabinet"],
    None:                             ["Ambient Rack", "Bulk Floor"],
}
PERISHABLE_CONDITIONS = ["Refrigerated 2-8C", "Protect from freezing, 5-30C",
                         "Ambient 15-25C, keep dry"]

# Every warehouse gets these 4 types first, so every product has a place
MUST_HAVE_TYPES = ["Ambient Rack", "Refrigerated", "Climate Controlled",
                   "Flammables Cabinet"]
EXTRA_TYPES = ["Ambient Rack", "Bulk Floor"]
TYPE_PREFIX = {"Ambient Rack": "AR", "Refrigerated": "RF",
               "Climate Controlled": "CC", "Flammables Cabinet": "FC",
               "Bulk Floor": "BF"}
TYPE_CAPACITY = {"Ambient Rack": (800, 3000), "Refrigerated": (200, 800),
                 "Climate Controlled": (300, 1200),
                 "Flammables Cabinet": (100, 500), "Bulk Floor": (2000, 10000)}

# unit of measure -> (cost range per unit, quantity range per batch)
UNITS = {
    "drum 200L":  ((450, 1600), (1, 12)),
    "tote 1000L": ((1800, 5000), (1, 4)),
    "pail 20L":   ((90, 350), (5, 60)),
    "pail 5kg":   ((40, 160), (10, 80)),
    "gallon":     ((25, 90), (20, 150)),
    "can 1kg":    ((12, 60), (24, 240)),
    "litre":      ((6, 40), (50, 500)),
    "kg":         ((5, 45), (50, 600)),
    "bottle 1L":  ((10, 50), (24, 300)),
    "tube 300ml": ((4, 18), (48, 600)),
    "cartridge":  ((8, 35), (48, 480)),
    "each":       ((1, 25), (50, 1000)),
    "box of 100": ((10, 60), (10, 200)),
    "roll":       ((3, 20), (24, 400)),
    "case":       ((30, 150), (5, 80)),
}

CATEGORY_WEIGHTS = {"adhesive": 30, "ink": 25, "coating": 30, "other": 15}

CATALOG = {
    "adhesive": {
        "items": ["Hot Melt Adhesive", "PVA Wood Glue", "Epoxy Structural Adhesive",
                  "Cyanoacrylate Instant Adhesive", "Polyurethane Construction Adhesive",
                  "Pressure-Sensitive Adhesive", "Water-Based Laminating Adhesive",
                  "Contact Cement", "Silicone Adhesive Sealant", "Case-Sealing Adhesive"],
        "uses": ["packaging lines", "woodworking", "metal bonding", "label application",
                 "flooring installation", "carton sealing", "film laminating"],
        "units": ["kg", "pail 20L", "drum 200L", "tube 300ml", "cartridge", "tote 1000L"],
    },
    "ink": {
        "items": ["Flexographic Water-Based Ink", "Solvent-Based Gravure Ink",
                  "UV-Curable Offset Ink", "Inkjet Pigment Ink", "Plastisol Screen Ink",
                  "Eco-Solvent Ink", "Low-Migration Packaging Ink", "Metallic Silver Ink"],
        "uses": ["corrugated boxes", "flexible packaging", "commercial printing",
                 "wide-format signage", "textile printing", "food packaging"],
        "units": ["kg", "can 1kg", "pail 5kg", "bottle 1L", "litre", "pail 20L"],
    },
    "coating": {
        "items": ["Epoxy Floor Coating", "Polyurethane Clear Coat", "Anti-Corrosion Primer",
                  "Powder Coating", "UV Overprint Varnish", "Acrylic Waterproof Coating",
                  "Intumescent Fire Coating", "Silicone Release Coating"],
        "uses": ["concrete floors", "steel structures", "printed sheets",
                 "roofing", "machinery parts", "label liners"],
        "units": ["litre", "gallon", "pail 20L", "drum 200L", "kg", "tote 1000L"],
    },
    "other": {
        "items": ["Mixing Cups", "Dispensing Nozzles", "Press Wash Solvent",
                  "Nitrile Gloves", "Applicator Brushes", "Glue Gun Cartridges",
                  "Masking Tape", "Lint-Free Wipes"],
        "uses": ["shop floor use", "press cleaning", "adhesive application",
                 "surface preparation", "worker safety"],
        "units": ["each", "box of 100", "roll", "case"],
    },
}
NON_PERISHABLE_CONDITIONS = {
    "adhesive": ["Ambient 15-25C, keep dry", "Flammable, keep away from heat", None],
    "ink":      ["Ambient 15-25C, keep dry", "Flammable, keep away from heat", None],
    "coating":  ["Ambient 15-25C, keep dry", "Flammable, keep away from heat", None],
    "other":    [None, None, "Ambient 15-25C, keep dry"],
}
BRANDS = ["Daka", "ProBond", "MapleTech", "NorthShield", "Summit",
          "ClearLine", "TrueFlex", "Polarix"]

WAREHOUSE_CITIES = ["Burnaby", "Calgary", "Mississauga", "Montreal", "Halifax",
                    "Winnipeg", "Edmonton", "Ottawa", "Quebec City", "Saskatoon"]
AREA_CODES = ["604", "778", "236", "250", "403", "587", "780", "306", "204",
              "416", "647", "905", "613", "514", "438", "418", "506", "902"]

MANAGER_TITLE = "Warehouse Manager"
SUPERVISOR_TITLES = ["Shift Supervisor", "Inventory Supervisor", "Shipping Supervisor"]
STAFF_TITLES = ["Warehouse Associate", "Forklift Operator", "Receiving Clerk",
                "Shipping Clerk", "Inventory Clerk", "Material Handler"]


# =====================================================================
# SMALL HELPERS
# =====================================================================
def rand_date(start, end):
    """Random date between start and end (both included)."""
    return start + timedelta(days=random.randint(0, (end - start).days))


def one_line(text):
    """Faker addresses have line breaks; turn them into commas."""
    return text.replace("\n", ", ")


def spread(total, buckets):
    """Give every bucket 1, then hand out the rest at random."""
    counts = [1] * buckets
    for _ in range(total - buckets):
        counts[random.randrange(buckets)] += 1
    return counts


# =====================================================================
# 1. WAREHOUSE + STORAGE_LOCATION
# =====================================================================
warehouses = []
for i in range(1, N_WAREHOUSES + 1):
    city = WAREHOUSE_CITIES[(i - 1) % len(WAREHOUSE_CITIES)]
    name = f"Daka {city} Distribution Centre"
    if i > len(WAREHOUSE_CITIES):          # keeps names unique if you add many
        name += f" {i}"
    warehouses.append({"warehouseID": f"W{i:03d}",
                       "warehouseName": name,
                       "address": one_line(fake.address())})

locations = []
locations_by_wh = {}
for w in warehouses:
    types = MUST_HAVE_TYPES + [random.choice(EXTRA_TYPES)
                               for _ in range(LOCATIONS_PER_WAREHOUSE - len(MUST_HAVE_TYPES))]
    numbers = {}
    for t in types:
        numbers[t] = numbers.get(t, 0) + 1
        loc = {"warehouseID": w["warehouseID"],
               "locationID": f"{TYPE_PREFIX[t]}-{numbers[t]:02d}",
               "storageType": t,
               "capacity": random.randint(*TYPE_CAPACITY[t])}
        locations.append(loc)
        locations_by_wh.setdefault(w["warehouseID"], []).append(loc)

# =====================================================================
# 2. SUPPLIER + SUPPLIER_PHONE
# =====================================================================
suppliers = []
for i in range(1, N_SUPPLIERS + 1):
    suppliers.append({"supplierID": f"S{i:05d}",
                      "supplierName": fake.company(),
                      "email": fake.unique.company_email(),
                      "address": None if random.random() < 0.05 else one_line(fake.address())})

supplier_phones = []
two_phone_share = max(0.0, min(1.0, (N_SUPPLIER_PHONES - N_SUPPLIERS) / N_SUPPLIERS))
for s in suppliers:
    how_many = 2 if random.random() < two_phone_share else 1
    numbers = []
    while len(numbers) < how_many:
        phone = random.choice(AREA_CODES) + "-" + fake.numerify("%##-####")
        if phone not in numbers:
            numbers.append(phone)
    for phone in numbers:
        supplier_phones.append({"supplierID": s["supplierID"], "phone": phone})

# =====================================================================
# 3. PRODUCT  (perishable = has a shelfLifeDays value)
# =====================================================================
products = []
used_names = set()
categories = list(CATEGORY_WEIGHTS)
for i in range(1, N_PRODUCTS + 1):
    category = random.choices(categories, weights=list(CATEGORY_WEIGHTS.values()))[0]
    info = CATALOG[category]
    item = random.choice(info["items"])
    while True:
        code = f"{random.choice('ABCDEFGHJKLMNPRSTUVWXYZ')}{random.randint(100, 999)}"
        name = f"{random.choice(BRANDS)} {item} {code}"
        if name not in used_names:
            used_names.add(name)
            break
    unit = random.choice(info["units"])
    description = None
    if random.random() > 0.10:
        description = f"{item} for {random.choice(info['uses'])}. Sold per {unit}."
    products.append({"productID": f"P{i:07d}",
                     "productName": name,
                     "description": description,
                     "unitOfMeasure": unit,
                     "storageCondition": None,      # set below
                     "category": category,
                     "shelfLifeDays": None,         # set below for perishables
                     "_cost": round(random.uniform(*UNITS[unit][0]), 2)})

# Pick the perishable ones (never "other" supplies like gloves)
candidates = [p for p in products if p["category"] != "other"]
n_perishable = min(round(N_PRODUCTS * PERISHABLE_SHARE), len(candidates))
perishable_ids = {p["productID"] for p in random.sample(candidates, n_perishable)}

for p in products:
    if p["productID"] in perishable_ids:
        p["storageCondition"] = random.choice(PERISHABLE_CONDITIONS)
        if p["storageCondition"] == "Refrigerated 2-8C":
            days = random.choice([90, 120, 180, 270, 365])
        else:
            days = random.choice([180, 270, 365, 540, 730])
        p["shelfLifeDays"] = days
    else:
        p["storageCondition"] = random.choice(NON_PERISHABLE_CONDITIONS[p["category"]])

product_by_id = {p["productID"]: p for p in products}
shelf_life = {p["productID"]: p["shelfLifeDays"] for p in products
              if p["shelfLifeDays"] is not None}

# =====================================================================
# 4. SUPPLIES  (every supplier sells >= 1 product, every product has >= 1 supplier)
# =====================================================================
supplies = {}                # (supplierID, productID) -> unitCost
products_of_supplier = {s["supplierID"]: [] for s in suppliers}


def add_supply(sid, pid):
    if (sid, pid) in supplies:
        return
    cost = product_by_id[pid]["_cost"] * random.uniform(0.85, 1.15)
    supplies[(sid, pid)] = round(cost, 2)
    products_of_supplier[sid].append(pid)


shuffled = [p["productID"] for p in products]
random.shuffle(shuffled)
for i, s in enumerate(suppliers):
    add_supply(s["supplierID"], shuffled[i % len(shuffled)])

has_supplier = {pid for (_, pid) in supplies}
for p in products:
    if p["productID"] not in has_supplier:
        add_supply(random.choice(suppliers)["supplierID"], p["productID"])

target = min(N_SUPPLIES, N_SUPPLIERS * N_PRODUCTS)
while len(supplies) < target:
    add_supply(random.choice(suppliers)["supplierID"], random.choice(products)["productID"])

supplies_rows = [{"supplierID": sid, "productID": pid, "unitCost": cost}
                 for (sid, pid), cost in supplies.items()]

# =====================================================================
# 5. EMPLOYEE  (managers -> supervisors -> staff, all in the same warehouse)
# =====================================================================
employees = []
staff_per_wh = [N_EMPLOYEES // N_WAREHOUSES] * N_WAREHOUSES
for i in range(N_EMPLOYEES % N_WAREHOUSES):
    staff_per_wh[i] += 1


def new_employee(role, title, wh, supervisor_id, hire_date):
    emp = {"employeeID": f"E{len(employees) + 1:05d}",
           "name": fake.name(),
           "jobTitle": title,
           "hireDate": hire_date,
           "warehouseID": wh,
           "supervisorID": supervisor_id,
           "_role": role}
    employees.append(emp)
    return emp


# Level 1: one manager per warehouse (hired long before the 2-year window)
manager_of = {}
for w in warehouses:
    manager_of[w["warehouseID"]] = new_employee(
        "manager", MANAGER_TITLE, w["warehouseID"], None,
        rand_date(date(2008, 1, 1), date(2022, 12, 31)))

# Level 2: supervisors report to their warehouse manager
supervisors_of = {}
for w, size in zip(warehouses, staff_per_wh):
    wid = w["warehouseID"]
    n_sup = max(1, round(size * 0.12))
    supervisors_of[wid] = [
        new_employee("supervisor", random.choice(SUPERVISOR_TITLES), wid,
                     manager_of[wid]["employeeID"],
                     rand_date(date(2012, 1, 1), date(2024, 6, 30)))
        for _ in range(n_sup)]

# Level 3: staff report to a supervisor of the same warehouse
for w, size in zip(warehouses, staff_per_wh):
    wid = w["warehouseID"]
    for _ in range(size - 1 - len(supervisors_of[wid])):
        if random.random() < 0.15:     # about 15% hired during the window
            hired = rand_date(START_DATE, END_DATE - timedelta(days=90))
        else:
            hired = rand_date(date(2015, 1, 1), START_DATE - timedelta(days=1))
        new_employee("staff", random.choice(STAFF_TITLES), wid,
                     random.choice(supervisors_of[wid])["employeeID"], hired)

employees_by_wh = {}
for e in employees:
    employees_by_wh.setdefault(e["warehouseID"], []).append(e)


def pick_employee(wid, on_date, roles):
    """Someone from this warehouse, with one of these roles, already hired."""
    ok = [e for e in employees_by_wh[wid] if e["_role"] in roles and e["hireDate"] <= on_date]
    return random.choice(ok) if ok else manager_of[wid]


# =====================================================================
# 6. PRODUCT_RECEIPT + BATCH
# =====================================================================
receipts = []
batches = []
supplier_weights = [random.uniform(0.2, 1.0) for _ in suppliers]   # some suppliers are bigger
receipt_dates = sorted(rand_date(START_DATE, END_DATE) for _ in range(N_RECEIPTS))
batches_per_receipt = spread(N_BATCHES, N_RECEIPTS)

for i, (r_date, n_lines) in enumerate(zip(receipt_dates, batches_per_receipt), 1):
    wid = random.choice(warehouses)["warehouseID"]
    receiver = pick_employee(wid, r_date, ("staff", "supervisor"))
    supplier = random.choices(suppliers, weights=supplier_weights)[0]
    receipt = {"receiptID": f"R{i:07d}",
               "receiptDate": r_date,
               "supplierID": supplier["supplierID"],
               "employeeID": receiver["employeeID"]}
    receipts.append(receipt)

    # Rule 4: only products this supplier actually supplies
    offer = products_of_supplier[supplier["supplierID"]]
    if n_lines <= len(offer):
        chosen = random.sample(offer, n_lines)
    else:
        chosen = [random.choice(offer) for _ in range(n_lines)]

    for pid in chosen:
        product = product_by_id[pid]
        allowed = CONDITION_TO_TYPES[product["storageCondition"]]
        loc = random.choice([l for l in locations_by_wh[wid] if l["storageType"] in allowed])
        # Rule 5: expiration only for perishables
        expires = r_date + timedelta(days=shelf_life[pid]) if pid in shelf_life else None
        batches.append({"batchID": f"B{len(batches) + 1:09d}",
                        "quantityReceived": random.randint(*UNITS[product["unitOfMeasure"]][1]),
                        "expirationDate": expires,
                        "receiptID": receipt["receiptID"],
                        "productID": pid,
                        "warehouseID": wid,
                        "locationID": loc["locationID"],
                        "_receiptDate": r_date})

batches_by_wh = {}
for b in batches:
    batches_by_wh.setdefault(b["warehouseID"], []).append(b)

# =====================================================================
# 7. DISPATCH + DISPATCH_DETAIL
# =====================================================================
def status_for(d):
    """Rule 8: old = mostly Delivered, recent = Pending/Shipped, a few Cancelled."""
    age = (END_DATE - d).days
    if age > 60:
        options = {"Delivered": 95, "Cancelled": 5}
    elif age > 14:
        options = {"Delivered": 60, "Shipped": 30, "Pending": 5, "Cancelled": 5}
    else:
        options = {"Pending": 50, "Shipped": 45, "Cancelled": 5}
    return random.choices(list(options), weights=list(options.values()))[0]


def available(wid, on_date):
    """Batches in this warehouse that can ship on this date (rules 6, 7, no expired)."""
    return [b for b in batches_by_wh.get(wid, [])
            if remaining[b["batchID"]] > 0
            and b["_receiptDate"] <= on_date
            and (b["expirationDate"] is None or on_date <= b["expirationDate"])]


remaining = {b["batchID"]: b["quantityReceived"] for b in batches}
dispatches = []
details = []
dispatch_dates = sorted(rand_date(START_DATE + timedelta(days=7), END_DATE)
                        for _ in range(N_DISPATCHES))
lines_per_dispatch = spread(N_DISPATCH_DETAILS, N_DISPATCHES)

for d_date, n_lines in zip(dispatch_dates, lines_per_dispatch):
    # Find a warehouse with stock on that date (if none, try a later date)
    for _ in range(200):
        stock = {w["warehouseID"]: available(w["warehouseID"], d_date) for w in warehouses}
        with_stock = [wid for wid, items in stock.items() if items]
        if with_stock:
            break
        if d_date >= END_DATE:
            break
        d_date = rand_date(d_date + timedelta(days=1), END_DATE)
    if not with_stock:
        print(f"Warning: no stock left for a dispatch on {d_date}; skipped it.")
        continue

    wid = random.choice(with_stock)
    authorizer = pick_employee(wid, d_date, ("supervisor", "manager"))
    dispatch = {"dispatchID": None,          # set after sorting by date
                "dispatchDate": d_date,
                "status": status_for(d_date),
                "employeeID": authorizer["employeeID"]}
    dispatches.append(dispatch)

    # Ship oldest-expiring / oldest-received stock first
    items = sorted(stock[wid], key=lambda b: (b["expirationDate"] or date.max,
                                              b["_receiptDate"], b["batchID"]))
    n = min(n_lines, len(items))
    for b in random.sample(items[:max(n * 3, 10)], n):
        left = remaining[b["batchID"]]
        qty = left if random.random() < 0.5 else random.randint(1, left)
        remaining[b["batchID"]] -= qty          # Rule 6 (Cancelled counts too)
        details.append({"_dispatch": dispatch, "batchID": b["batchID"],
                        "quantityDispatched": qty})

# IDs in date order
dispatches.sort(key=lambda x: x["dispatchDate"])
for i, d in enumerate(dispatches, 1):
    d["dispatchID"] = f"D{i:07d}"
for row in details:
    row["dispatchID"] = row["_dispatch"]["dispatchID"]


# =====================================================================
# 8. SELF-CHECK in Python (stops the script if any rule is broken)
# =====================================================================
def check_rules():
    emp = {e["employeeID"]: e for e in employees}
    rec = {r["receiptID"]: r for r in receipts}
    bat = {b["batchID"]: b for b in batches}
    dis = {d["dispatchID"]: d for d in dispatches}
    loc_type = {(l["warehouseID"], l["locationID"]): l["storageType"] for l in locations}

    for e in employees:                                            # Rule 3
        if e["supervisorID"]:
            s = emp[e["supervisorID"]]
            assert s["employeeID"] != e["employeeID"], "self-supervision"
            assert s["warehouseID"] == e["warehouseID"], "supervisor in other warehouse"
    for b in batches:
        r = rec[b["receiptID"]]
        assert (r["supplierID"], b["productID"]) in supplies, "Rule 4"
        if b["productID"] in shelf_life:                           # Rule 5
            assert b["expirationDate"] == r["receiptDate"] + timedelta(days=shelf_life[b["productID"]])
        else:
            assert b["expirationDate"] is None
        assert emp[r["employeeID"]]["warehouseID"] == b["warehouseID"], "batch warehouse"
        assert emp[r["employeeID"]]["hireDate"] <= r["receiptDate"], "receipt before hire"
        assert loc_type[(b["warehouseID"], b["locationID"])] in \
            CONDITION_TO_TYPES[product_by_id[b["productID"]]["storageCondition"]], "storage type"
    shipped = {}
    for row in details:
        b, d = bat[row["batchID"]], dis[row["dispatchID"]]
        shipped[b["batchID"]] = shipped.get(b["batchID"], 0) + row["quantityDispatched"]
        assert d["dispatchDate"] >= b["_receiptDate"], "Rule 7"
        assert b["expirationDate"] is None or d["dispatchDate"] <= b["expirationDate"], "expired"
        assert emp[d["employeeID"]]["warehouseID"] == b["warehouseID"], "dispatch warehouse"
        assert emp[d["employeeID"]]["hireDate"] <= d["dispatchDate"], "dispatch before hire"
    for bid, total in shipped.items():                             # Rule 6
        assert total <= bat[bid]["quantityReceived"], "Rule 6"


check_rules()


# =====================================================================
# 8b. DELIBERATE IMPERFECTIONS (added AFTER the self-check on purpose)
#     The clean data above stays exactly the same; these changes are
#     made on top, so checks.sql has real problems to find.
#     None of them breaks a schema constraint, so the load still works.
# =====================================================================
N_STRAY_SPACES = 8          # product names with a leading/trailing space
N_DUPLICATE_NAMES = 3       # products that copy another product's name
N_MISSING_EXPIRATION = 6    # perishable batches with no expirationDate

imperfections = {}

# Imperfection 1: stray spaces in product names (typing / copy-paste errors)
spaced = random.sample(products, N_STRAY_SPACES)
for p in spaced:
    # leading spaces only: some collations ignore trailing spaces in comparisons
    p["productName"] = random.choice([" ", "  "]) + p["productName"]
imperfections["product names with stray spaces"] = [p["productID"] for p in spaced]

# Imperfection 2: duplicate catalogue entries (same name, different productID)
untouched = [p for p in products if p not in spaced]
dup_pairs = []
for original in random.sample(untouched, N_DUPLICATE_NAMES):
    same_cat = [p for p in untouched
                if p["category"] == original["category"] and p is not original
                and p["productName"] not in (o["productName"] for o, _ in dup_pairs)]
    copy = random.choice(same_cat)
    copy["productName"] = original["productName"]
    dup_pairs.append((original, copy))
imperfections["duplicate product names"] = [(o["productID"], c["productID"]) for o, c in dup_pairs]

# Imperfection 3: perishable batches received without an expiration date
#                 (breaks business rule 5, which no constraint enforces)
perishable_batches = [b for b in batches if b["expirationDate"] is not None]
missing = random.sample(perishable_batches, N_MISSING_EXPIRATION)
for b in missing:
    b["expirationDate"] = None
imperfections["perishable batches with no expirationDate"] = [b["batchID"] for b in missing]


# =====================================================================
# 9. WRITE THE SQL FILE
# =====================================================================
def sql_value(v):
    if v is None:
        return "NULL"
    if isinstance(v, float):
        return f"{v:.2f}"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, date):
        return f"'{v.isoformat()}'"
    text = str(v).replace("\\", "\\\\").replace("'", "''")    # O'Brien -> O''Brien
    return f"'{text}'"


def write_inserts(f, table, columns, rows):
    f.write(f"-- {table}: {len(rows)} rows\n")
    for start in range(0, len(rows), ROWS_PER_INSERT):
        chunk = rows[start:start + ROWS_PER_INSERT]
        f.write(f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n")
        f.write(",\n".join("  (" + ", ".join(sql_value(r[c]) for c in columns) + ")"
                           for r in chunk))
        f.write(";\n\n")


# Parents before children
TABLES = [
    ("WAREHOUSE", ["warehouseID", "warehouseName", "address"], warehouses),
    ("SUPPLIER", ["supplierID", "supplierName", "email", "address"], suppliers),
    ("PRODUCT", ["productID", "productName", "description", "unitOfMeasure",
                 "storageCondition", "category", "shelfLifeDays"], products),
    ("SUPPLIER_PHONE", ["supplierID", "phone"], supplier_phones),
    ("SUPPLIES", ["supplierID", "productID", "unitCost"], supplies_rows),
    ("STORAGE_LOCATION", ["warehouseID", "locationID", "storageType", "capacity"], locations),
    ("EMPLOYEE", ["employeeID", "name", "jobTitle", "hireDate", "warehouseID",
                  "supervisorID"], employees),
    ("PRODUCT_RECEIPT", ["receiptID", "receiptDate", "supplierID", "employeeID"], receipts),
    ("DISPATCH", ["dispatchID", "dispatchDate", "status", "employeeID"], dispatches),
    ("BATCH", ["batchID", "quantityReceived", "expirationDate", "receiptID", "productID",
               "warehouseID", "locationID"], batches),
    ("DISPATCH_DETAIL", ["dispatchID", "batchID", "quantityDispatched"], details),
]


def storage_check_sql():
    """Builds the storage-type check from CONDITION_TO_TYPES so they never drift apart."""
    parts = []
    for cond, types in CONDITION_TO_TYPES.items():
        type_list = ", ".join(sql_value(t) for t in types)
        test = "p.storageCondition IS NULL" if cond is None \
            else f"p.storageCondition = {sql_value(cond)}"
        parts.append(f"({test} AND sl.storageType IN ({type_list}))")
    return ("SELECT b.batchID, p.storageCondition, sl.storageType\n"
            "FROM BATCH b\n"
            "JOIN PRODUCT p ON p.productID = b.productID\n"
            "JOIN STORAGE_LOCATION sl ON sl.warehouseID = b.warehouseID "
            "AND sl.locationID = b.locationID\n"
            "WHERE NOT (" + "\n        OR ".join(parts) + ");")


count_query = "\nUNION ALL ".join(
    f"SELECT '{name}' AS tableName, COUNT(*) AS totalRows FROM {name}"
    for name, _, _ in TABLES) + ";"

CHECKS = f"""
/* =====================================================================
   CHECK QUERIES - remove the comment marks to run them.
   Every query below "Rule" should return 0 rows, EXCEPT Rule 5a:
   it returns the {N_MISSING_EXPIRATION} batches whose expirationDate was removed on
   purpose (deliberate imperfection 3, see section 8b of the script).
   =====================================================================

-- Row count per table
{count_query}

-- Rule 3a: nobody supervises themselves
SELECT employeeID FROM EMPLOYEE WHERE supervisorID = employeeID;

-- Rule 3b: supervisor works in a different warehouse
SELECT e.employeeID, e.warehouseID, s.employeeID AS supervisorID, s.warehouseID AS supervisorWarehouse
FROM EMPLOYEE e
JOIN EMPLOYEE s ON s.employeeID = e.supervisorID
WHERE s.warehouseID <> e.warehouseID;

-- Rule 4: batch product NOT supplied by the receipt's supplier
SELECT b.batchID, r.supplierID, b.productID
FROM BATCH b
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
LEFT JOIN SUPPLIES s ON s.supplierID = r.supplierID AND s.productID = b.productID
WHERE s.supplierID IS NULL;

-- Rule 5a: perishable batch with a missing or wrong expirationDate
SELECT b.batchID, r.receiptDate, p.shelfLifeDays, b.expirationDate
FROM BATCH b
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
JOIN PRODUCT p ON p.productID = b.productID
WHERE p.shelfLifeDays IS NOT NULL
  AND (b.expirationDate IS NULL
       OR b.expirationDate <> DATE_ADD(r.receiptDate, INTERVAL p.shelfLifeDays DAY));

-- Rule 5b: non-perishable batch that has an expirationDate
SELECT b.batchID, b.expirationDate
FROM BATCH b
JOIN PRODUCT p ON p.productID = b.productID
WHERE p.shelfLifeDays IS NULL AND b.expirationDate IS NOT NULL;

-- Rule 6: more dispatched than received
SELECT b.batchID, b.quantityReceived, SUM(dd.quantityDispatched) AS totalDispatched
FROM BATCH b
JOIN DISPATCH_DETAIL dd ON dd.batchID = b.batchID
GROUP BY b.batchID, b.quantityReceived
HAVING SUM(dd.quantityDispatched) > b.quantityReceived;

-- Rule 7: dispatched before the batch was received
SELECT dd.dispatchID, dd.batchID, d.dispatchDate, r.receiptDate
FROM DISPATCH_DETAIL dd
JOIN DISPATCH d ON d.dispatchID = dd.dispatchID
JOIN BATCH b ON b.batchID = dd.batchID
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
WHERE d.dispatchDate < r.receiptDate;

-- Extra: batch stored in a different warehouse than the employee who received it
SELECT b.batchID, b.warehouseID, e.warehouseID AS receiverWarehouse
FROM BATCH b
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
JOIN EMPLOYEE e ON e.employeeID = r.employeeID
WHERE e.warehouseID <> b.warehouseID;

-- Extra: dispatch includes a batch from another warehouse than the authorizer's
SELECT dd.dispatchID, dd.batchID, b.warehouseID, e.warehouseID AS authorizerWarehouse
FROM DISPATCH_DETAIL dd
JOIN DISPATCH d ON d.dispatchID = dd.dispatchID
JOIN EMPLOYEE e ON e.employeeID = d.employeeID
JOIN BATCH b ON b.batchID = dd.batchID
WHERE e.warehouseID <> b.warehouseID;

-- Extra: dispatched after the batch expired
SELECT dd.dispatchID, dd.batchID, d.dispatchDate, b.expirationDate
FROM DISPATCH_DETAIL dd
JOIN DISPATCH d ON d.dispatchID = dd.dispatchID
JOIN BATCH b ON b.batchID = dd.batchID
WHERE b.expirationDate IS NOT NULL AND d.dispatchDate > b.expirationDate;

-- Extra: employee received or authorized something before being hired
SELECT r.receiptID AS recordID, r.receiptDate AS recordDate, e.hireDate
FROM PRODUCT_RECEIPT r JOIN EMPLOYEE e ON e.employeeID = r.employeeID
WHERE r.receiptDate < e.hireDate
UNION ALL
SELECT d.dispatchID, d.dispatchDate, e.hireDate
FROM DISPATCH d JOIN EMPLOYEE e ON e.employeeID = d.employeeID
WHERE d.dispatchDate < e.hireDate;

-- Extra: product stored in the wrong kind of location
{storage_check_sql()}

-- Extra: product with no supplier / receipt with no batch / dispatch with no lines
SELECT p.productID FROM PRODUCT p
LEFT JOIN SUPPLIES s ON s.productID = p.productID WHERE s.productID IS NULL;
SELECT r.receiptID FROM PRODUCT_RECEIPT r
LEFT JOIN BATCH b ON b.receiptID = r.receiptID WHERE b.batchID IS NULL;
SELECT d.dispatchID FROM DISPATCH d
LEFT JOIN DISPATCH_DETAIL dd ON dd.dispatchID = d.dispatchID WHERE dd.dispatchID IS NULL;

-- Rule 8 (look, not 0 rows): status mix by age of the dispatch
SELECT status,
       SUM(DATEDIFF('{END_DATE.isoformat()}', dispatchDate) > 60)  AS olderThan60Days,
       SUM(DATEDIFF('{END_DATE.isoformat()}', dispatchDate) BETWEEN 15 AND 60) AS days15to60,
       SUM(DATEDIFF('{END_DATE.isoformat()}', dispatchDate) <= 14) AS last14Days
FROM DISPATCH
GROUP BY status;

*/
"""

with open(OUTPUT_FILE, "w", encoding="utf-8", newline="\n") as f:
    f.write("USE Daka;\n\n")
    f.write(f"-- Fake data for Daka. Seed {SEED}, dates {START_DATE} to {END_DATE}.\n")
    f.write("-- Run on EMPTY tables (it inserts fixed IDs).\n\n")
    f.write("SET NAMES utf8mb4;\n\n")
    f.write("START TRANSACTION;\n\n")
    for table, columns, rows in TABLES:
        write_inserts(f, table, columns, rows)
    f.write("COMMIT;\n")
    f.write(CHECKS)

print(f"Done. Wrote {OUTPUT_FILE}")
print(f"  (perishable products: {len(shelf_life)})")
for table, _, rows in TABLES:
    print(f"  {table:<20} {len(rows):>6}")
print("Deliberate imperfections:")
for what, ids in imperfections.items():
    print(f"  {what}: {len(ids)} -> {ids}")
