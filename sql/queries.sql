USE Daka;

-- ------------
-- Queries (section 6 of the report)
-- ------------

-- Q1 Which products, and how much of each, went out in dispatch D0000046,
--    and in which other dispatches were the same batches also used?
SELECT
    D.dispatchID,
    D.dispatchDate,
    D.status,
    B.batchID,
    P.productID,
    P.productName,
    DE.quantityDispatched,
    P.unitOfMeasure,
    OD.dispatchID AS otherDispatchID
FROM DISPATCH D
    JOIN DISPATCH_DETAIL DE ON D.dispatchID = DE.dispatchID
    JOIN BATCH B            ON DE.batchID   = B.batchID
    JOIN PRODUCT P          ON B.productID  = P.productID
    LEFT JOIN DISPATCH_DETAIL OD ON OD.batchID    = B.batchID
                                AND OD.dispatchID <> D.dispatchID
WHERE D.dispatchID = 'D0000046'
ORDER BY B.batchID;

-- Q2 Which perishable batches expired in the last 30 days or will expire in the next 30 days?
SELECT
    b.batchID,
    p.productName,
    b.expirationDate,
    IF(b.expirationDate < CURDATE(),
        'Expired',
        'Expires soon') AS status
FROM
    BATCH b
        JOIN
    PRODUCT p ON b.productID = p.productID
WHERE
    p.shelfLifeDays IS NOT NULL
        AND b.expirationDate BETWEEN CURDATE() - INTERVAL 30 DAY AND CURDATE() + INTERVAL 30 DAY
ORDER BY b.expirationDate;

-- Q3 Which status groups in each warehouse have at least 10 dispatches
--    authorized by its employees, from most to fewest?
SELECT
    w.warehouseName, d.status, COUNT(*) AS totalDispatches
FROM
    DISPATCH d
        JOIN
    EMPLOYEE e ON e.employeeID = d.employeeID
        JOIN
    WAREHOUSE w ON w.warehouseID = e.warehouseID
GROUP BY w.warehouseName , d.status
HAVING COUNT(*) >= 10
ORDER BY w.warehouseName , totalDispatches DESC;

-- Q4 How many receipts and how many units did each warehouse receive in 2025,
--    from highest to lowest?
SELECT
    w.warehouseID,
    w.warehouseName,
    COUNT(DISTINCT b.receiptID) AS totalReceipts,
    SUM(b.quantityReceived) AS totalUnitsReceived
FROM WAREHOUSE w
JOIN BATCH b ON b.warehouseID = w.warehouseID
JOIN PRODUCT_RECEIPT r ON r.receiptID = b.receiptID
WHERE r.receiptDate >= '2025-01-01'
  AND r.receiptDate < '2026-01-01'
GROUP BY w.warehouseID, w.warehouseName
ORDER BY totalUnitsReceived DESC, totalReceipts DESC;

-- Q5 For October 2026, how many dispatches and units are there in each status
--    (Pending, Shipped, Delivered, Cancelled)?
SELECT
    d.status,
    COUNT(DISTINCT d.dispatchID) AS totalDispatches,
    SUM(dd.quantityDispatched) AS totalUnitsDispatched
FROM DISPATCH d
JOIN DISPATCH_DETAIL dd ON dd.dispatchID = d.dispatchID
WHERE d.dispatchDate >= '2026-10-01'
  AND d.dispatchDate < '2026-11-01'
GROUP BY d.status
ORDER BY totalDispatches DESC;

-- Q6 How many receipts and units did each warehouse's employees receive?
SELECT
    w.warehouseID,
    w.warehouseName,
    COUNT(DISTINCT r.receiptID) AS totalReceiptsByEmployees,
    SUM(b.quantityReceived) AS totalUnitsByEmployees
FROM WAREHOUSE w
JOIN EMPLOYEE e ON e.warehouseID = w.warehouseID
JOIN PRODUCT_RECEIPT r ON r.employeeID = e.employeeID
JOIN BATCH b ON b.receiptID = r.receiptID
GROUP BY w.warehouseID, w.warehouseName
ORDER BY totalUnitsByEmployees DESC, totalReceiptsByEmployees DESC;
