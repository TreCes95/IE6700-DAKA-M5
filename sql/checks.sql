USE Daka;

-- ------------
-- PART 1: Constraints at work
-- Every statement here breaks a rule on purpose, so MySQL rejects it.
-- (In Workbench: Query > Continue on SQL Error, or run them one by one)
-- ------------

-- EXPECT AN ERROR: duplicate primary key (S00001 already exists) -> Error 1062
INSERT INTO SUPPLIER (supplierID, supplierName, email, address)
VALUES ('S00001', 'Brown, James and Ferrell', 'new@test.com', NULL);

-- EXPECT AN ERROR: duplicate email (uq_supplier_email) -> Error 1062
INSERT INTO SUPPLIER (supplierID, supplierName, email, address)
VALUES ('S99999', 'Copy Inc', 'tasha01@dyer.com', NULL);

-- EXPECT AN ERROR: email cannot be NULL -> Error 1048
INSERT INTO SUPPLIER (supplierID, supplierName, email, address)
VALUES ('SUP998', 'No Email Inc', NULL, '789 Null Rd');

-- EXPECT AN ERROR: invalid category (chk_product_category) -> Error 3819
INSERT INTO PRODUCT (productID, productName, description, unitOfMeasure, storageCondition, category, shelfLifeDays)
VALUES ('PRD99999', 'Industrial Solvent', 'Test item', 'litre', NULL, 'solvent', NULL);

-- EXPECT AN ERROR: shelf life must be > 0 (chk_shelf_life_positive) -> Error 3819
INSERT INTO PRODUCT (productID, productName, description, unitOfMeasure, storageCondition, category, shelfLifeDays)
VALUES ('PRD99998', 'Bad Ink', NULL, 'kg', NULL, 'ink', 0);

-- EXPECT AN ERROR: invalid status (chk_dispatch_status) -> Error 3819
INSERT INTO DISPATCH (dispatchID, dispatchDate, status, employeeID)
VALUES ('D9999999', '2026-11-27', 'Lost', 'E00001');

-- EXPECT AN ERROR: quantity must be > 0 (chk_quantity_received) -> Error 3819
INSERT INTO BATCH (batchID, quantityReceived, expirationDate, receiptID, productID, warehouseID, locationID)
VALUES ('B999999999', 0, NULL, 'R0000001', 'P0000001', 'W001', 'AR-01');

-- EXPECT AN ERROR: product P9999999 does not exist (fk_batch_product) -> Error 1452
INSERT INTO BATCH (batchID, quantityReceived, expirationDate, receiptID, productID, warehouseID, locationID)
VALUES ('B999999998', 10, NULL, 'R0000001', 'P9999999', 'W001', 'AR-01');

-- EXPECT AN ERROR: W001 still has employees (fk_employee_warehouse, RESTRICT) -> Error 1451
DELETE FROM WAREHOUSE WHERE warehouseID = 'W001';


-- ------------
-- PART 2: Checking the data
-- ------------

-- Imperfection 1: product names with stray spaces (expected: 8)
SELECT COUNT(*) FROM PRODUCT
WHERE productName <> TRIM(productName);

-- Imperfection 2: same product name used twice (expected: 3 names)
SELECT productName, COUNT(*) FROM PRODUCT
GROUP BY productName
HAVING COUNT(*) > 1;

-- Imperfection 3: perishable batches with no expiration date (expected: 6)
SELECT COUNT(*) FROM BATCH b
JOIN PRODUCT p ON p.productID = b.productID
WHERE p.shelfLifeDays IS NOT NULL AND b.expirationDate IS NULL;

-- Handled by: fix imperfections 1 and 3 (2 is kept: different pack sizes)
SET SQL_SAFE_UPDATES = 0;

UPDATE PRODUCT
SET productName = TRIM(productName)
WHERE productName <> TRIM(productName);

UPDATE BATCH b
JOIN PRODUCT p ON p.productID = b.productID
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
SET b.expirationDate = DATE_ADD(r.receiptDate, INTERVAL p.shelfLifeDays DAY)
WHERE p.shelfLifeDays IS NOT NULL AND b.expirationDate IS NULL;

SET SQL_SAFE_UPDATES = 1;

-- ------------
-- Rules the database cannot enforce (expected: 0 rows, except R11)
-- ------------

-- R1: a batch never ships more than it received (Cancelled excluded)
SELECT b.batchID, b.quantityReceived, SUM(dd.quantityDispatched) AS totalDispatched
FROM BATCH b
JOIN DISPATCH_DETAIL dd ON dd.batchID = b.batchID
JOIN DISPATCH d ON d.dispatchID = dd.dispatchID
WHERE d.status <> 'Cancelled'
GROUP BY b.batchID, b.quantityReceived
HAVING SUM(dd.quantityDispatched) > b.quantityReceived;

-- R2: the batch's product is supplied by the receipt's supplier
SELECT b.batchID, r.supplierID, b.productID
FROM BATCH b
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
LEFT JOIN SUPPLIES s ON s.supplierID = r.supplierID AND s.productID = b.productID
WHERE s.supplierID IS NULL;

-- R3: a perishable batch has an expiration date (0 after the fix)
SELECT b.batchID, b.productID
FROM BATCH b
JOIN PRODUCT p ON p.productID = b.productID
WHERE p.shelfLifeDays IS NOT NULL AND b.expirationDate IS NULL;

-- R4: expiration date is after the receipt date
SELECT b.batchID, r.receiptDate, b.expirationDate
FROM BATCH b
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
WHERE b.expirationDate <= r.receiptDate;

-- R5: a batch is stored in the warehouse of the employee who received it
SELECT b.batchID, b.warehouseID, e.warehouseID AS receiverWarehouse
FROM BATCH b
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
JOIN EMPLOYEE e ON e.employeeID = r.employeeID
WHERE e.warehouseID <> b.warehouseID;

-- R6: a batch is stored in a location that suits its product
SELECT b.batchID, p.storageCondition, sl.storageType
FROM BATCH b
JOIN PRODUCT p ON p.productID = b.productID
JOIN STORAGE_LOCATION sl ON sl.warehouseID = b.warehouseID AND sl.locationID = b.locationID
WHERE NOT ((p.storageCondition = 'Ambient 15-25C, keep dry'       AND sl.storageType IN ('Ambient Rack', 'Bulk Floor'))
        OR (p.storageCondition = 'Refrigerated 2-8C'              AND sl.storageType = 'Refrigerated')
        OR (p.storageCondition = 'Protect from freezing, 5-30C'   AND sl.storageType = 'Climate Controlled')
        OR (p.storageCondition = 'Flammable, keep away from heat' AND sl.storageType = 'Flammables Cabinet')
        OR (p.storageCondition IS NULL                             AND sl.storageType IN ('Ambient Rack', 'Bulk Floor')));

-- R7: nobody supervises themselves
SELECT employeeID FROM EMPLOYEE
WHERE supervisorID = employeeID;

-- R8: every receipt has a batch, every dispatch has a line
SELECT r.receiptID FROM PRODUCT_RECEIPT r
LEFT JOIN BATCH b ON b.receiptID = r.receiptID
WHERE b.batchID IS NULL;

SELECT d.dispatchID FROM DISPATCH d
LEFT JOIN DISPATCH_DETAIL dd ON dd.dispatchID = d.dispatchID
WHERE dd.dispatchID IS NULL;

-- R9: every warehouse has a storage location
SELECT w.warehouseID FROM WAREHOUSE w
LEFT JOIN STORAGE_LOCATION sl ON sl.warehouseID = w.warehouseID
WHERE sl.locationID IS NULL;

-- R10: every supplier supplies a product, every product has a supplier
SELECT s.supplierID FROM SUPPLIER s
LEFT JOIN SUPPLIES x ON x.supplierID = s.supplierID
WHERE x.supplierID IS NULL;

SELECT p.productID FROM PRODUCT p
LEFT JOIN SUPPLIES x ON x.productID = p.productID
WHERE x.productID IS NULL;

-- R11: a location never exceeds its capacity (expected: 40 rows, mixed units)
SELECT sl.warehouseID, sl.locationID, sl.capacity, SUM(b.quantityReceived) AS totalQuantity
FROM STORAGE_LOCATION sl
JOIN BATCH b ON b.warehouseID = sl.warehouseID AND b.locationID = sl.locationID
GROUP BY sl.warehouseID, sl.locationID, sl.capacity
HAVING SUM(b.quantityReceived) > sl.capacity;

-- ------------
-- Sensible values: smallest and largest values
-- ------------
SELECT MIN(quantityReceived), MAX(quantityReceived) FROM BATCH;
SELECT MIN(quantityDispatched), MAX(quantityDispatched) FROM DISPATCH_DETAIL;
SELECT MIN(unitCost), MAX(unitCost) FROM SUPPLIES;
SELECT MIN(capacity), MAX(capacity) FROM STORAGE_LOCATION;
SELECT MIN(shelfLifeDays), MAX(shelfLifeDays) FROM PRODUCT;
SELECT MIN(receiptDate), MAX(receiptDate) FROM PRODUCT_RECEIPT;
SELECT MIN(dispatchDate), MAX(dispatchDate) FROM DISPATCH;
SELECT MIN(hireDate), MAX(hireDate) FROM EMPLOYEE;
SELECT MIN(expirationDate), MAX(expirationDate) FROM BATCH;
