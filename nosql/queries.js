// queries.js: DAKA NoSQL queries (MongoDB)
use("daka");

// Q1 (simple): Which warehouses have a refrigerated storage location?
db.warehouses.find(
  { "locations.storageType": "Refrigerated" },
  { warehouseName: 1 }
);

// Q2 (multiple conditions): Which perishable batches expire in 2026 and have more than 50 units received?
db.batches.find({
  expirationDate: { $gte: new Date("2026-01-01"), $lt: new Date("2027-01-01") },
  quantityReceived: { $gt: 50 }
});

// Q3 (aggregation): How many batches does each product category have, and what is its earliest expiration date?
db.batches.aggregate([
  { $lookup: { from: "products", localField: "productID", foreignField: "_id", as: "product" } },
  { $unwind: "$product" },
  { $group: { _id: "$product.category",
              batches: { $sum: 1 },
              earliestExpiry: { $min: "$expirationDate" } } },
  { $sort: { batches: -1 } }
]);