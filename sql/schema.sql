-- Re-runnable: drops the schema and builds it again from scratch
DROP SCHEMA IF EXISTS Daka;
CREATE SCHEMA Daka;
USE Daka;

-- ------------
-- Tables with no foreign keys 
-- ------------

CREATE TABLE SUPPLIER (
	supplierID			CHAR(6)			NOT NULL,
    supplierName		VARCHAR(200)	NOT NULL,
    email				VARCHAR(100)	NOT NULL,
    address				VARCHAR(200)	NULL,
    PRIMARY KEY (supplierID),
    CONSTRAINT uq_supplier_email		UNIQUE (email)
    );
    
CREATE TABLE WAREHOUSE (
	warehouseID			CHAR(4)					NOT NULL,
    warehouseName		VARCHAR(100)			NOT NULL,
    address				VARCHAR(200)			NOT NULL,
    PRIMARY KEY (warehouseID),
    CONSTRAINT uq_warehouse_warehouseName	UNIQUE (warehouseName)
    );

-- Table 3 - Superclass Product + subclass PerishableProduct merged into one table.
-- A product is PERISHABLE when shelfLifeDays has a value (NOT NULL).
-- A product is NOT perishable when shelfLifeDays is NULL.
-- No isPerishable flag is needed: it would repeat what shelfLifeDays already says.
CREATE TABLE PRODUCT (
    productID           CHAR(8)         NOT NULL,
    productName         VARCHAR(100)    NOT NULL,
    description         VARCHAR(255)    NULL,
    unitOfMeasure       VARCHAR(20)     NOT NULL,
    storageCondition    VARCHAR(50)     NULL,
    category            VARCHAR(10)     NOT NULL
                        COMMENT 'adhesive, ink, coating; anything else = other',
    shelfLifeDays       INT             NULL                                  -- NULL = not perishable
                        COMMENT 'NULL = not perishable; value = perishable',
    PRIMARY KEY (productID),
    CONSTRAINT chk_product_category     CHECK (category IN ('adhesive', 'ink', 'coating', 'other')),
    CONSTRAINT chk_shelf_life_positive  CHECK (shelfLifeDays > 0)            -- NULL passes, numbers must be > 0
);


-- -------
-- Tables that reference the tables above
-- -------

CREATE TABLE SUPPLIER_PHONE (
    supplierID           CHAR(6)         NOT NULL,                    -- TABLE SUPPLIER
    phone		         VARCHAR(20)     NOT NULL,
    PRIMARY KEY (supplierID,phone),
    CONSTRAINT fk_phone_supplier		FOREIGN KEY (supplierID)
    REFERENCES SUPPLIER (supplierID)
    ON DELETE CASCADE 												   -- a phone cannot exist without its supplier
	ON UPDATE CASCADE);												   -- Every child row that uses that ID changes automatically too.
    
-- Table 5 - M:N relationship Supplies with attribute unitCost
CREATE TABLE SUPPLIES (
    supplierID      CHAR(6)         NOT NULL,
    productID       CHAR(8)         NOT NULL,
    unitCost        DECIMAL(10,2)   NOT NULL,
    PRIMARY KEY (supplierID, productID),
    CONSTRAINT fk_supplies_supplier FOREIGN KEY (supplierID)
        REFERENCES SUPPLIER (supplierID)
        ON DELETE CASCADE           -- price agreement cannot outlive its supplier
        ON UPDATE CASCADE,
    CONSTRAINT fk_supplies_product  FOREIGN KEY (productID)
        REFERENCES PRODUCT (productID)
        ON DELETE CASCADE           -- price agreement cannot outlive its product
        ON UPDATE CASCADE,
    CONSTRAINT chk_unit_cost        CHECK (unitCost >= 0));

-- Table 7 - Weak entity StorageLocation (PK = owner key + partial key)
CREATE TABLE STORAGE_LOCATION (
    warehouseID     CHAR(4)         NOT NULL,
    locationID      VARCHAR(10)     NOT NULL,
    storageType     VARCHAR(30)     NOT NULL,
    capacity        INT             NOT NULL,
    PRIMARY KEY (warehouseID, locationID),
    CONSTRAINT fk_location_warehouse FOREIGN KEY (warehouseID)
        REFERENCES WAREHOUSE (warehouseID)
        ON DELETE CASCADE           -- a location exists only inside its warehouse
        ON UPDATE CASCADE,
    CONSTRAINT chk_capacity_positive CHECK (capacity > 0)
);

-- Table 8 - Works at (FK warehouseID) + unary Supervises (FK supervisorID)
CREATE TABLE EMPLOYEE (
    employeeID      CHAR(6)         NOT NULL,
    name            VARCHAR(100)    NOT NULL,
    jobTitle        VARCHAR(50)     NOT NULL,
    hireDate        DATE            NOT NULL,
    warehouseID     CHAR(4)         NOT NULL,
    supervisorID    CHAR(6)         NULL,     -- NULL = top-level manager
    PRIMARY KEY (employeeID),
    CONSTRAINT fk_employee_warehouse FOREIGN KEY (warehouseID)
        REFERENCES WAREHOUSE (warehouseID)
        ON DELETE RESTRICT          -- employees must be reassigned first
        ON UPDATE CASCADE,
    CONSTRAINT fk_employee_supervisor FOREIGN KEY (supervisorID)
        REFERENCES EMPLOYEE (employeeID)
        ON DELETE SET NULL          -- supervised employees stay with the company
        ON UPDATE CASCADE
    -- NOTE: "an employee does not supervise themselves" cannot be a CHECK here:
    -- MySQL forbids a CHECK on a column used by a FK action (SET NULL),
    -- error 3823. Plan for M4: a BEFORE INSERT / BEFORE UPDATE trigger.
);

-- ---------------------------------------------------------------------
-- Tables that need EMPLOYEE
-- ---------------------------------------------------------------------

-- Table 9 - delivers (FK supplierID) + receives (FK employeeID)
CREATE TABLE PRODUCT_RECEIPT (
    receiptID       CHAR(8)         NOT NULL,
    receiptDate     DATE            NOT NULL,
    supplierID      CHAR(6)         NOT NULL,
    employeeID      CHAR(6)         NOT NULL,
    PRIMARY KEY (receiptID),
    CONSTRAINT fk_receipt_supplier  FOREIGN KEY (supplierID)
        REFERENCES SUPPLIER (supplierID)
        ON DELETE RESTRICT          -- receipts are the record of what was delivered
        ON UPDATE CASCADE,
    CONSTRAINT fk_receipt_employee  FOREIGN KEY (employeeID)
        REFERENCES EMPLOYEE (employeeID)
        ON DELETE RESTRICT          -- a receipt must keep who received it
        ON UPDATE CASCADE
);

-- Table 11 - authorizes (FK employeeID)
CREATE TABLE DISPATCH (
    dispatchID      CHAR(8)         NOT NULL,
    dispatchDate    DATE            NOT NULL,
    status          VARCHAR(20)     NOT NULL,
    employeeID      CHAR(6)         NOT NULL,
    PRIMARY KEY (dispatchID),
    CONSTRAINT fk_dispatch_employee FOREIGN KEY (employeeID)
        REFERENCES EMPLOYEE (employeeID)
        ON DELETE RESTRICT          -- a dispatch must keep who authorized it
        ON UPDATE CASCADE,
    CONSTRAINT chk_dispatch_status  CHECK (status IN ('Pending', 'Shipped', 'Delivered', 'Cancelled'))
);

-- ---------------------------------------------------------------------
-- BATCH (needs PRODUCT_RECEIPT, PRODUCT, STORAGE_LOCATION)
-- ---------------------------------------------------------------------

-- Table 10 - contains (receiptID), belongs to (productID), holds (composite FK)
CREATE TABLE BATCH (
    batchID             CHAR(10)        NOT NULL,
    quantityReceived    INT             NOT NULL,
    expirationDate      DATE            NULL,
    receiptID           CHAR(8)         NOT NULL,
    productID           CHAR(8)         NOT NULL,
    warehouseID         CHAR(4)         NOT NULL,
    locationID          VARCHAR(10)     NOT NULL,
    PRIMARY KEY (batchID),
    CONSTRAINT fk_batch_receipt     FOREIGN KEY (receiptID)
        REFERENCES PRODUCT_RECEIPT (receiptID)
        ON DELETE RESTRICT          -- each batch must stay traceable to its delivery
        ON UPDATE CASCADE,
    CONSTRAINT fk_batch_product     FOREIGN KEY (productID)
        REFERENCES PRODUCT (productID)
        ON DELETE RESTRICT          -- stock cannot lose its product
        ON UPDATE CASCADE,
    CONSTRAINT fk_batch_location    FOREIGN KEY (warehouseID, locationID)   -- ONE FK, two columns,
        REFERENCES STORAGE_LOCATION (warehouseID, locationID)               -- same order as the PK
        ON DELETE RESTRICT          -- batches must be moved first
        ON UPDATE CASCADE,
    CONSTRAINT chk_quantity_received CHECK (quantityReceived > 0)
);

-- ---------------------------------------------------------------------
-- DISPATCH_DETAIL (needs DISPATCH and BATCH)
-- ---------------------------------------------------------------------

-- Table 12 - weak entity DispatchDetail, PK = both owner keys
CREATE TABLE DISPATCH_DETAIL (
    dispatchID          CHAR(8)         NOT NULL,
    batchID             CHAR(10)        NOT NULL,
    quantityDispatched  INT             NOT NULL,
    PRIMARY KEY (dispatchID, batchID),
    CONSTRAINT fk_detail_dispatch   FOREIGN KEY (dispatchID)
        REFERENCES DISPATCH (dispatchID)
        ON DELETE CASCADE           -- the lines belong to the dispatch
        ON UPDATE CASCADE,
    CONSTRAINT fk_detail_batch      FOREIGN KEY (batchID)
        REFERENCES BATCH (batchID)
        ON DELETE RESTRICT          -- dispatch history must stay traceable to its batch
        ON UPDATE CASCADE,
    CONSTRAINT chk_quantity_dispatched CHECK (quantityDispatched > 0)
);