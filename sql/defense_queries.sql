-- ========================================================================
-- DAKA Warehouse Inventory - Defense demo queries (MySQL Workbench)
-- Team Latin_Power - IE 6700, Fall 2026
-- 10 queries covering: simple, aggregate, inner join, outer join, nested,
-- correlated, NOT EXISTS, ALL, set operation (UNION),
-- subquery in SELECT and subquery in FROM.
-- =====================================================================

-- Q1 (simple): Which products must be stored refrigerated?
SELECT productID, productName, storageCondition
FROM PRODUCT
WHERE storageCondition LIKE 'Refrigerated%';

-- Q2 (inner join): Which products were shipped in dispatch D0000046, and how many units of each?
SELECT DD.dispatchID, P.productName, P.unitOfMeasure, DD.quantityDispatched
FROM DISPATCH_DETAIL DD
INNER JOIN BATCH B   ON DD.batchID = B.batchID
INNER JOIN PRODUCT P ON B.productID = P.productID
WHERE DD.dispatchID = 'D0000046';

-- Q3 (outer join): Which products have never been received (no batch)?
SELECT P.productID, P.productName
FROM PRODUCT P
LEFT JOIN BATCH B ON P.productID = B.productID
WHERE B.batchID IS NULL;

-- Q4 (nested subquery): Which employees authorized at least one Cancelled dispatch?
SELECT employeeID, name
FROM EMPLOYEE
WHERE employeeID IN (SELECT employeeID FROM DISPATCH WHERE status = 'Cancelled');

-- Q5 (correlated subquery): For each product, which supplier offers the lowest unit cost?
SELECT S1.productID, S1.supplierID, S1.unitCost
FROM SUPPLIES S1
WHERE S1.unitCost = (SELECT MIN(S2.unitCost)
                     FROM SUPPLIES S2
                     WHERE S2.productID = S1.productID)
ORDER BY S1.productID;

-- Q6 (NOT EXISTS): Which batches expired before 2026-11-27 and were never shipped
-- on a dispatch that is not Cancelled?
SELECT B.batchID, B.expirationDate, B.quantityReceived
FROM BATCH B
WHERE B.expirationDate < '2026-11-27'
  AND NOT EXISTS (SELECT 1
                  FROM DISPATCH_DETAIL DD
                  JOIN DISPATCH D ON DD.dispatchID = D.dispatchID
                  WHERE D.status <> 'Cancelled'
                    AND DD.batchID = B.batchID);

-- Q7 (ALL + aggregate): Which warehouse cancels the most dispatches?
SELECT E.warehouseID, COUNT(*) AS dispatchesCancelled
FROM DISPATCH D
INNER JOIN EMPLOYEE E ON D.employeeID = E.employeeID
WHERE D.status = 'Cancelled'
GROUP BY E.warehouseID
HAVING COUNT(*) >= ALL (SELECT COUNT(*)
                        FROM DISPATCH D2
                        INNER JOIN EMPLOYEE E2 ON D2.employeeID = E2.employeeID
                        WHERE D2.status = 'Cancelled'
                        GROUP BY E2.warehouseID);

-- Q8 (set operation): Which employees registered a receipt OR authorized a dispatch?
-- UNION removes duplicate values (like DISTINCT); UNION ALL keeps them.
SELECT employeeID FROM PRODUCT_RECEIPT
UNION
SELECT employeeID FROM DISPATCH;

-- Q9 (subquery in SELECT): How many batches does each warehouse hold?
SELECT w.warehouseName,
       (SELECT COUNT(*)
        FROM BATCH b
        WHERE b.warehouseID = w.warehouseID) AS numBatches
FROM WAREHOUSE w;

-- Q10 (subquery in FROM + aggregate): Average and maximum number of lines per dispatch?
SELECT AVG(n) AS avgLines, MAX(n) AS maxLines
FROM (SELECT dispatchID, COUNT(*) AS n
      FROM DISPATCH_DETAIL
      GROUP BY dispatchID) AS t;
