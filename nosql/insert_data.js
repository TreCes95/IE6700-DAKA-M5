// insert_data.js: DAKA NoSQL (MongoDB)
use("daka");

// ---------- warehouses (locations embedded) ----------
db.warehouses.insertMany([
  { _id: "W001", warehouseName: "Daka Burnaby Distribution Centre",
    address: "433 Jill Springs, New Roberttown, BC K9X 4A9",
    locations: [
      { locationID: "CC-01", storageType: "Climate Controlled", capacity: 1054 },
      { locationID: "FC-01", storageType: "Flammables Cabinet", capacity: 152 }
    ] },
  { _id: "W002", warehouseName: "Daka Calgary Distribution Centre",
    address: "9402 Peterson Drives, Port Matthew, BC E5P1P8",
    locations: [
      { locationID: "AR-02", storageType: "Ambient Rack", capacity: 2639 },
      { locationID: "FC-01", storageType: "Flammables Cabinet", capacity: 212 }
    ] },
  { _id: "W003", warehouseName: "Daka Mississauga Distribution Centre",
    address: "84959 Janet Cape Apt. 413, South Joshuastad, MB P2J3L9",
    locations: [
      { locationID: "BF-02", storageType: "Bulk Floor", capacity: 2792 },
      { locationID: "RF-01", storageType: "Refrigerated", capacity: 544 }
    ] },
  { _id: "W004", warehouseName: "Daka Montreal Distribution Centre",
    address: "6483 Cameron Trail, East Lydiamouth, NS C4J8N7",
    locations: [
      { locationID: "AR-02", storageType: "Ambient Rack", capacity: 2281 },
      { locationID: "CC-01", storageType: "Climate Controlled", capacity: 865 }
    ] },
  { _id: "W005", warehouseName: "Daka Halifax Distribution Centre",
    address: "2388 Burgess Meadow, Coxberg, ON C3B3E7",
    locations: [
      { locationID: "AR-01", storageType: "Ambient Rack", capacity: 1126 },
      { locationID: "RF-01", storageType: "Refrigerated", capacity: 438 }
    ] }
]);


// ---------- products ----------
db.products.insertMany([
  { _id: "P0000005", productName: "NorthShield Solvent-Based Gravure Ink R524",
    description: "Solvent-Based Gravure Ink for wide-format signage. Sold per pail 20L.",
    unitOfMeasure: "pail 20L", storageCondition: "Ambient 15-25C, keep dry", category: "ink" },
  { _id: "P0000038", productName: "ProBond Low-Migration Packaging Ink E909",
    description: "Flexographic Water-Based Ink for commercial printing. Sold per can 1kg.",
    unitOfMeasure: "can 1kg", storageCondition: "Ambient 15-25C, keep dry", category: "ink", shelfLifeDays: 540 },
  { _id: "P0000090", productName: "Summit Eco-Solvent Ink N711",
    description: "Eco-Solvent Ink for wide-format signage. Sold per bottle 1L.",
    unitOfMeasure: "bottle 1L", storageCondition: "Ambient 15-25C, keep dry", category: "ink" },
  { _id: "P0000121", productName: "TrueFlex Polyurethane Clear Coat X786",
    description: "Polyurethane Clear Coat for printed sheets. Sold per kg.",
    unitOfMeasure: "kg", storageCondition: "Protect from freezing, 5-30C", category: "coating", shelfLifeDays: 540 },
  { _id: "P0000128", productName: "MapleTech Solvent-Based Gravure Ink K185",
    description: "Solvent-Based Gravure Ink for textile printing. Sold per pail 5kg.",
    unitOfMeasure: "pail 5kg", storageCondition: "Refrigerated 2-8C", category: "ink", shelfLifeDays: 120 },
  { _id: "P0000189", productName: "Daka Polyurethane Construction Adhesive L392",
    description: "Polyurethane Construction Adhesive for woodworking. Sold per kg.",
    unitOfMeasure: "kg", storageCondition: "Flammable, keep away from heat", category: "adhesive" },
  { _id: "P0000246", productName: "Summit Water-Based Laminating Adhesive F242",
    description: "Water-Based Laminating Adhesive for woodworking. Sold per drum 200L.",
    unitOfMeasure: "drum 200L", storageCondition: "Flammable, keep away from heat", category: "adhesive" },
  { _id: "P0000248", productName: "MapleTech Inkjet Pigment Ink R209",
    unitOfMeasure: "pail 5kg", storageCondition: "Protect from freezing, 5-30C", category: "ink", shelfLifeDays: 365 },
  { _id: "P0000263", productName: "TrueFlex Low-Migration Packaging Ink R337",
    description: "Low-Migration Packaging Ink for food packaging. Sold per pail 20L.",
    unitOfMeasure: "pail 20L", storageCondition: "Refrigerated 2-8C", category: "ink", shelfLifeDays: 270 },
  { _id: "P0000296", productName: "TrueFlex Flexographic Water-Based Ink H606",
    description: "Flexographic Water-Based Ink for food packaging. Sold per kg.",
    unitOfMeasure: "kg", category: "ink" }
]);


// ---------- batches (references to products and warehouses) ----------
db.batches.insertMany([
  { _id: "B000000001", quantityReceived: 577, productID: "P0000189", warehouseID: "W002", locationID: "FC-01" },
  { _id: "B000000003", quantityReceived: 6,   productID: "P0000246", warehouseID: "W001", locationID: "FC-01" },
  { _id: "B000000005", quantityReceived: 74,  expirationDate: new Date("2025-11-28"),
    productID: "P0000248", warehouseID: "W004", locationID: "CC-01" },
  { _id: "B000000006", quantityReceived: 15,  productID: "P0000005", warehouseID: "W004", locationID: "AR-02" },
  { _id: "B000000007", quantityReceived: 598, productID: "P0000296", warehouseID: "W005", locationID: "AR-01" },
  { _id: "B000000008", quantityReceived: 46,  expirationDate: new Date("2025-03-30"),
    productID: "P0000128", warehouseID: "W005", locationID: "RF-01" },
  { _id: "B000000010", quantityReceived: 58,  productID: "P0000090", warehouseID: "W003", locationID: "BF-02" },
  { _id: "B000000012", quantityReceived: 32,  expirationDate: new Date("2025-08-28"),
    productID: "P0000263", warehouseID: "W003", locationID: "RF-01" },
  { _id: "B000000015", quantityReceived: 474, expirationDate: new Date("2026-05-26"),
    productID: "P0000121", warehouseID: "W001", locationID: "CC-01" },
  { _id: "B000000023", quantityReceived: 53,  expirationDate: new Date("2026-05-29"),
    productID: "P0000038", warehouseID: "W002", locationID: "AR-02" }
]);