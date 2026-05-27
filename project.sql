-- =================================================
-- ONLINE FOOD ORDERING SYSTEM — COMPLETE DATABASE
-- =================================================
-- HOW TO USE:
--   1. Open MySQL Workbench or CMD
--   2. Run: CREATE DATABASE IF NOT EXISTS food_ordering;
--   3. Run: USE food_ordering;
--   4. Then paste and run this entire file
-- =================================================


CREATE DATABASE IF NOT EXISTS food_ordering;
USE food_ordering;


-- -----------------------------------------------
-- DROP TABLES (safe re-run order — children first)
-- -----------------------------------------------
DROP TABLE IF EXISTS PriceComparison;
DROP TABLE IF EXISTS CompetitorMenuItem;
DROP TABLE IF EXISTS CompetitorApp;
DROP TABLE IF EXISTS Delivery;
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS OrderItems;
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS FoodItem;
DROP TABLE IF EXISTS Restaurant;
DROP TABLE IF EXISTS Customer;


-- ===============================
-- 1. CREATE TABLES
-- ===============================

CREATE TABLE Customer (
    CustomerID INT PRIMARY KEY AUTO_INCREMENT,
    Name       VARCHAR(100) NOT NULL,
    Email      VARCHAR(100) UNIQUE NOT NULL,
    Phone      VARCHAR(15)  UNIQUE NOT NULL,
    Address    TEXT NOT NULL
);

CREATE TABLE Restaurant (
    RestaurantID INT PRIMARY KEY AUTO_INCREMENT,
    Name         VARCHAR(100) NOT NULL,
    Location     TEXT NOT NULL,
    Phone        VARCHAR(15) UNIQUE NOT NULL,
    Rating       DECIMAL(2,1)
);

CREATE TABLE FoodItem (
    FoodItemID   INT PRIMARY KEY AUTO_INCREMENT,
    RestaurantID INT NOT NULL,
    Name         VARCHAR(100) NOT NULL,
    Price        DECIMAL(8,2) NOT NULL,
    Availability BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (RestaurantID) REFERENCES Restaurant(RestaurantID)
);

CREATE TABLE Orders (
    OrderID      INT PRIMARY KEY AUTO_INCREMENT,
    CustomerID   INT NOT NULL,
    RestaurantID INT NOT NULL,
    OrderDate    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    Status       VARCHAR(50) DEFAULT 'Pending',
    TotalAmount  DECIMAL(10,2),
    FOREIGN KEY (CustomerID)   REFERENCES Customer(CustomerID),
    FOREIGN KEY (RestaurantID) REFERENCES Restaurant(RestaurantID)
);

CREATE TABLE OrderItems (
    OrderItemID INT PRIMARY KEY AUTO_INCREMENT,
    OrderID     INT NOT NULL,
    FoodItemID  INT NOT NULL,
    Quantity    INT NOT NULL,
    SubTotal    DECIMAL(10,2),
    FOREIGN KEY (OrderID)    REFERENCES Orders(OrderID)   ON DELETE CASCADE,
    FOREIGN KEY (FoodItemID) REFERENCES FoodItem(FoodItemID)
);

CREATE TABLE Payment (
    PaymentID     INT PRIMARY KEY AUTO_INCREMENT,
    OrderID       INT NOT NULL,
    PaymentMethod VARCHAR(50),
    PaymentStatus VARCHAR(50),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID) ON DELETE CASCADE
);

CREATE TABLE Delivery (
    DeliveryID         INT PRIMARY KEY AUTO_INCREMENT,
    OrderID            INT NOT NULL,
    DeliveryPersonName VARCHAR(100),
    DeliveryStatus     VARCHAR(50),
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID) ON DELETE CASCADE
);

CREATE TABLE CompetitorApp (
    AppID      INT PRIMARY KEY AUTO_INCREMENT,
    AppName    VARCHAR(100) NOT NULL,
    Region     VARCHAR(100),
    ServiceFee DECIMAL(5,2) DEFAULT 0
);

CREATE TABLE CompetitorMenuItem (
    CompMenuItemID  INT PRIMARY KEY AUTO_INCREMENT,
    AppID           INT NOT NULL,
    RestaurantID    INT NOT NULL,
    FoodItemID      INT,
    ItemName        VARCHAR(100) NOT NULL,
    CompetitorPrice DECIMAL(8,2) NOT NULL,
    RecordedDate    DATE DEFAULT (CURRENT_DATE),
    FOREIGN KEY (AppID)        REFERENCES CompetitorApp(AppID),
    FOREIGN KEY (RestaurantID) REFERENCES Restaurant(RestaurantID),
    FOREIGN KEY (FoodItemID)   REFERENCES FoodItem(FoodItemID)
);

-- NOTE: GENERATED ALWAYS AS requires MySQL 5.7+
-- If you get an error on PriceDiff, remove that column and compute it in queries
CREATE TABLE PriceComparison (
    ComparisonID   INT PRIMARY KEY AUTO_INCREMENT,
    FoodItemID     INT NOT NULL,
    CompMenuItemID INT NOT NULL,
    OurPrice       DECIMAL(8,2) NOT NULL,
    TheirPrice     DECIMAL(8,2) NOT NULL,
    PriceDiff      DECIMAL(8,2) GENERATED ALWAYS AS (OurPrice - TheirPrice) STORED,
    ComparedOn     DATE DEFAULT (CURRENT_DATE),
    FOREIGN KEY (FoodItemID)     REFERENCES FoodItem(FoodItemID),
    FOREIGN KEY (CompMenuItemID) REFERENCES CompetitorMenuItem(CompMenuItemID)
);


-- ===============================
-- 2. INSERT DATA
-- ===============================

INSERT INTO Restaurant (Name, Location, Phone, Rating) VALUES
('Pizza Palace',   'New York',    '9000000001', 4.5),
('Burger Hub',     'Los Angeles', '9000000002', 4.2),
('Italiano',       'Chicago',     '9000000003', 4.6),
('Chinese Corner', 'Houston',     '9000000004', 4.1),
('Biryani House',  'Dallas',      '9000000005', 4.7);

INSERT INTO Customer (Name, Email, Phone, Address) VALUES
('Alice',   'a1@gmail.com',  '1000000001', 'NY'),
('Bob',     'a2@gmail.com',  '1000000002', 'LA'),
('Charlie', 'a3@gmail.com',  '1000000003', 'Chicago'),
('David',   'a4@gmail.com',  '1000000004', 'Houston'),
('Emma',    'a5@gmail.com',  '1000000005', 'Phoenix'),
('Frank',   'a6@gmail.com',  '1000000006', 'Dallas'),
('Grace',   'a7@gmail.com',  '1000000007', 'Austin'),
('Henry',   'a8@gmail.com',  '1000000008', 'SD'),
('Ivy',     'a9@gmail.com',  '1000000009', 'SJ'),
('Jack',    'a10@gmail.com', '1000000010', 'Seattle'),
('Kathy',   'a11@gmail.com', '1000000011', 'Boston'),
('Leo',     'a12@gmail.com', '1000000012', 'Denver'),
('Mia',     'a13@gmail.com', '1000000013', 'Miami'),
('Noah',    'a14@gmail.com', '1000000014', 'Atlanta'),
('Olivia',  'a15@gmail.com', '1000000015', 'Orlando'),
('Paul',    'a16@gmail.com', '1000000016', 'Vegas'),
('Queen',   'a17@gmail.com', '1000000017', 'Detroit'),
('Ryan',    'a18@gmail.com', '1000000018', 'Portland'),
('Sophia',  'a19@gmail.com', '1000000019', 'San Antonio'),
('Tom',     'a20@gmail.com', '1000000020', 'Columbus');

INSERT INTO FoodItem (RestaurantID, Name, Price) VALUES
(1,'Pizza1',10),   (1,'Pizza2',12),    (1,'Pizza3',13),   (1,'Pizza4',11),
(2,'Burger1',8),   (2,'Burger2',9),    (2,'Burger3',7),   (2,'Burger4',11),
(3,'Pasta',10),    (3,'Spaghetti',11), (3,'Lasagna',12),  (3,'Bread',5),
(4,'Rice',9),      (4,'Noodles',8),    (4,'Rolls',6),     (4,'Manchurian',7),
(5,'Biryani1',12), (5,'Biryani2',14),  (5,'Biryani3',11), (5,'Chicken',13);

INSERT INTO Orders (CustomerID, RestaurantID, TotalAmount, Status) VALUES
(1,1,23,'Confirmed'), (2,2,15,'Pending'),   (3,3,10,'Delivered'),
(4,1,11,'Confirmed'), (5,2,18,'Pending'),   (6,3,22,'Delivered'),
(7,4,16,'Confirmed'), (8,5,25,'Pending'),   (9,1,10,'Delivered'),
(10,2,9,'Confirmed'), (11,3,11,'Pending'),  (12,4,17,'Delivered'),
(13,5,14,'Confirmed'),(14,1,13,'Pending'),  (15,2,7,'Delivered'),
(16,3,12,'Confirmed'),(17,4,8,'Pending'),   (18,5,13,'Delivered'),
(19,1,12,'Confirmed'),(20,2,11,'Pending');

INSERT INTO OrderItems (OrderID, FoodItemID, Quantity, SubTotal) VALUES
(1,1,1,10),  (1,2,1,12),  (2,5,1,8),   (2,6,1,9),
(3,9,1,10),  (4,4,1,11),  (5,7,2,14),  (6,10,2,22),
(7,13,1,9),  (8,17,2,25), (9,1,1,10),  (10,6,1,9),
(11,10,1,11),(12,14,2,17),(13,18,1,14),(14,3,1,13),
(15,7,1,7),  (16,11,1,12),(17,14,1,8), (18,20,1,13);

INSERT INTO Payment (OrderID, PaymentMethod, PaymentStatus) VALUES
(1,'Card','Paid'),   (2,'Cash','Pending'), (3,'UPI','Paid'),
(4,'Card','Paid'),   (5,'Cash','Pending'), (6,'UPI','Paid'),
(7,'Card','Paid'),   (8,'Cash','Pending'), (9,'UPI','Paid'),
(10,'Card','Paid'),  (11,'Cash','Pending'),(12,'UPI','Paid'),
(13,'Card','Paid'),  (14,'Cash','Pending'),(15,'UPI','Paid'),
(16,'Card','Paid'),  (17,'Cash','Pending'),(18,'UPI','Paid'),
(19,'Card','Paid'),  (20,'Cash','Pending');

INSERT INTO Delivery (OrderID, DeliveryPersonName, DeliveryStatus) VALUES
(1,'John','Delivered'),   (2,'Mike','Assigned'),   (3,'Sam','Delivered'),
(4,'Alex','OnWay'),       (5,'Chris','Assigned'),  (6,'David','Delivered'),
(7,'Leo','OnWay'),        (8,'Tom','Assigned'),    (9,'Nick','Delivered'),
(10,'Ryan','OnWay'),      (11,'Ben','Assigned'),   (12,'Luke','Delivered'),
(13,'Mark','OnWay'),      (14,'Paul','Assigned'),  (15,'Steve','Delivered'),
(16,'Harry','OnWay'),     (17,'James','Assigned'), (18,'Oliver','Delivered'),
(19,'Ethan','OnWay'),     (20,'Noah','Assigned');

INSERT INTO CompetitorApp (AppName, Region, ServiceFee) VALUES
('Swiggy',    'India', 15.00),
('Zomato',    'India', 18.00),
('DoorDash',  'USA',   20.00),
('Uber Eats', 'USA',   15.00),
('Grubhub',   'USA',   12.00);

INSERT INTO CompetitorMenuItem (AppID, RestaurantID, FoodItemID, ItemName, CompetitorPrice, RecordedDate) VALUES
(1, 1, 1,  'Pizza1',   11.50, CURRENT_DATE),
(2, 1, 1,  'Pizza1',   12.00, CURRENT_DATE),
(3, 1, 2,  'Pizza2',   13.00, CURRENT_DATE),
(4, 1, 2,  'Pizza2',   11.00, CURRENT_DATE),
(1, 2, 5,  'Burger1',   8.50, CURRENT_DATE),
(2, 2, 5,  'Burger1',   9.00, CURRENT_DATE),
(3, 3, 9,  'Pasta',    11.50, CURRENT_DATE),
(4, 5, 17, 'Biryani1', 13.00, CURRENT_DATE),
(2, 5, 18, 'Biryani2', 15.00, CURRENT_DATE),
(1, 4, 13, 'Rice',      9.50, CURRENT_DATE);

INSERT INTO PriceComparison (FoodItemID, CompMenuItemID, OurPrice, TheirPrice) VALUES
(1,  1,  10.00, 11.50),
(1,  2,  10.00, 12.00),
(2,  3,  12.00, 13.00),
(2,  4,  12.00, 11.00),
(5,  5,   8.00,  8.50),
(5,  6,   8.00,  9.00),
(9,  7,  10.00, 11.50),
(17, 8,  12.00, 13.00),
(18, 9,  14.00, 15.00),
(13, 10,  9.00,  9.50);


-- ==========================================
-- 3. STORED PROCEDURES & FUNCTIONS
-- ==========================================

DELIMITER $$

CREATE PROCEDURE AddCustomer(
    IN p_Name VARCHAR(100),
    IN p_Email VARCHAR(100),
    IN p_Phone VARCHAR(15),
    IN p_Address TEXT
)
BEGIN
    INSERT INTO Customer(Name, Email, Phone, Address)
    VALUES(p_Name, p_Email, p_Phone, p_Address);
END $$

CREATE PROCEDURE PlaceOrder(
    IN p_CustomerID INT,
    IN p_RestaurantID INT,
    IN p_TotalAmount DECIMAL(10,2)
)
BEGIN
    INSERT INTO Orders(CustomerID, RestaurantID, TotalAmount, Status)
    VALUES(p_CustomerID, p_RestaurantID, p_TotalAmount, 'Pending');
END $$

CREATE PROCEDURE AddOrderItem(
    IN p_OrderID INT,
    IN p_FoodItemID INT,
    IN p_Quantity INT,
    IN p_SubTotal DECIMAL(10,2)
)
BEGIN
    INSERT INTO OrderItems(OrderID, FoodItemID, Quantity, SubTotal)
    VALUES(p_OrderID, p_FoodItemID, p_Quantity, p_SubTotal);
END $$

CREATE PROCEDURE UpdateOrderStatus(
    IN p_OrderID INT,
    IN p_Status VARCHAR(50)
)
BEGIN
    UPDATE Orders SET Status = p_Status WHERE OrderID = p_OrderID;
END $$

CREATE PROCEDURE ProcessPayment(
    IN p_OrderID INT,
    IN p_Method VARCHAR(50),
    IN p_Status VARCHAR(50)
)
BEGIN
    INSERT INTO Payment(OrderID, PaymentMethod, PaymentStatus)
    VALUES(p_OrderID, p_Method, p_Status);
END $$

CREATE PROCEDURE AssignDelivery(
    IN p_OrderID INT,
    IN p_DeliveryPerson VARCHAR(100),
    IN p_Status VARCHAR(50)
)
BEGIN
    INSERT INTO Delivery(OrderID, DeliveryPersonName, DeliveryStatus)
    VALUES(p_OrderID, p_DeliveryPerson, p_Status);
END $$

CREATE PROCEDURE DeleteOrder(IN p_OrderID INT)
BEGIN
    DELETE FROM Orders WHERE OrderID = p_OrderID;
END $$

CREATE PROCEDURE GetCheapestApp(IN p_FoodItemID INT)
BEGIN
    SELECT ca.AppName, cm.CompetitorPrice
    FROM CompetitorMenuItem cm
    JOIN CompetitorApp ca ON cm.AppID = ca.AppID
    WHERE cm.FoodItemID = p_FoodItemID
    ORDER BY cm.CompetitorPrice ASC
    LIMIT 1;
END $$

CREATE PROCEDURE ComparePrices(IN p_FoodItemID INT)
BEGIN
    SELECT
        f.Name AS FoodItem,
        ca.AppName,
        pc.OurPrice,
        pc.TheirPrice,
        pc.PriceDiff
    FROM PriceComparison pc
    JOIN FoodItem f          ON pc.FoodItemID     = f.FoodItemID
    JOIN CompetitorMenuItem cm ON pc.CompMenuItemID = cm.CompMenuItemID
    JOIN CompetitorApp ca    ON cm.AppID           = ca.AppID
    WHERE f.FoodItemID = p_FoodItemID;
END $$

CREATE FUNCTION GetTotalOrders(p_CustomerID INT)
RETURNS INT
DETERMINISTIC
BEGIN
    DECLARE totalOrders INT;
    SELECT COUNT(*) INTO totalOrders FROM Orders WHERE CustomerID = p_CustomerID;
    RETURN totalOrders;
END $$

CREATE FUNCTION GetCustomerSpending(p_CustomerID INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
    DECLARE totalSpent DECIMAL(10,2);
    SELECT SUM(TotalAmount) INTO totalSpent FROM Orders WHERE CustomerID = p_CustomerID;
    RETURN IFNULL(totalSpent, 0);
END $$

CREATE FUNCTION GetLowestPrice(p_FoodItemID INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
    DECLARE minPrice DECIMAL(10,2);
    SELECT MIN(CompetitorPrice) INTO minPrice
    FROM CompetitorMenuItem WHERE FoodItemID = p_FoodItemID;
    RETURN minPrice;
END $$

DELIMITER ;


-- ==========================================
-- 4. TEST CALLS
-- ==========================================

CALL AddCustomer('New User', 'newuser@gmail.com', '9999999999', 'California');
CALL PlaceOrder(1, 2, 25.00);
CALL AddOrderItem(1, 5, 2, 16.00);
CALL UpdateOrderStatus(1, 'Delivered');
CALL ProcessPayment(1, 'Card', 'Paid');
CALL AssignDelivery(1, 'John Rider', 'OnWay');
CALL ComparePrices(1);
CALL GetCheapestApp(1);

SELECT GetTotalOrders(1);
SELECT GetCustomerSpending(1);
SELECT GetLowestPrice(1);