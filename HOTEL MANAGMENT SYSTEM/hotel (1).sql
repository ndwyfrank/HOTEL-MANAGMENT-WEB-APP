-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Apr 30, 2025 at 09:24 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `hotel`
--

-- --------------------------------------------------------

--
-- Table structure for table `admin`
--

CREATE TABLE `admin` (
  `Admin_ID` varchar(80) NOT NULL,
  `Username` varchar(80) NOT NULL,
  `Password` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `bills`
--

CREATE TABLE `bills` (
  `BILLS_ID` varchar(80) NOT NULL,
  `CUSTOMER_ID` varchar(80) NOT NULL,
  `SERVICES` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL CHECK (json_valid(`SERVICES`)),
  `TOTAL_PRICE` int(20) NOT NULL,
  `PAYED` char(1) NOT NULL DEFAULT 'N',
  `DATE` date NOT NULL,
  `Days` int(5) NOT NULL,
  `room_id` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `bills`
--

INSERT INTO `bills` (`BILLS_ID`, `CUSTOMER_ID`, `SERVICES`, `TOTAL_PRICE`, `PAYED`, `DATE`, `Days`, `room_id`) VALUES
('20250417113122_OGI0W1', '20250417110852_G5R8G9', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-17', 0, '20250417110833_7AGWR9'),
('20250417161757_Z59ECN', '20250417120852_R1WD51', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-17', 0, '20250417120736_4RZPKG'),
('20250417162426_UVR4FT', '20250417161834_EQ7QLF', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-17', 0, '20250417120736_4RZPKG'),
('20250417162443_7TY3S0', '20250417120816_D4W8UU', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-17', 0, '20250417120717_1AFA18'),
('20250417162448_4Q0KSK', '20250417110852_G5R8G9', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-17', 0, '20250417110833_7AGWR9'),
('20250419210734_0QATUU', '20250418120101_OPRI5S', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-19', 0, '20250417110833_7AGWR9'),
('20250419211604_X2WCML', '20250419210944_Y0VCWN', '[{\"service\": \"Room Charge\", \"price\": 80000}]', 80000, 'Y', '2025-04-19', 4, '20250417110833_7AGWR9'),
('20250429110204_CQOVVO', '20250429110118_1B33WM', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-29', 0, '20250417120736_4RZPKG'),
('20250429110231_PMNBRY', '20250429103656_JNZW8Q', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-29', 0, '20250417120717_1AFA18'),
('20250429110251_J1Q6NR', '20250429103436_O1IBJF', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-29', 0, '20250417110833_7AGWR9'),
('20250429134336_LFF2K0', '20250429134209_8XVK6K', '[{\"service\": \"Room Charge\", \"price\": 220000}]', 220000, 'Y', '2025-04-29', 11, '20250417110833_7AGWR9'),
('20250430074107_BBG302', '20250429171419_V13OW2', '[{\"service\": \"Room Charge\", \"price\": 550000}]', 550000, 'Y', '2025-04-30', 11, '20250417120736_4RZPKG'),
('20250430074255_AFGU2Y', '20250429135711_ZPFRM9', '[{\"service\": \"Room Charge\", \"price\": 20000}]', 20000, 'Y', '2025-04-30', 1, '20250417110833_7AGWR9'),
('20250430074302_IL07XG', '20250429154150_U47NWR', '[{\"service\": \"Room Charge\", \"price\": 40000}]', 40000, 'Y', '2025-04-30', 1, '20250417120717_1AFA18'),
('20250430113049_USJ27O', '20250429171419_V13OW2', '[{\"service\": \"Room Charge\", \"price\": 400000}]', 400000, 'Y', '2025-04-30', 10, '20250417120717_1AFA18'),
('20250430175224_SOO90P', '20250429171419_V13OW2', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'Y', '2025-04-30', 0, '20250417120736_4RZPKG'),
('20250430194025_8S7M7D', '20250429171419_V13OW2', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'N', '2025-04-30', 0, '20250417120717_1AFA18'),
('20250430194029_NDIRSR', '20250429154150_U47NWR', '[{\"service\": \"Room Charge\", \"price\": 0}]', 0, 'N', '2025-04-30', 0, '20250417120736_4RZPKG');

-- --------------------------------------------------------

--
-- Table structure for table `bookings`
--

CREATE TABLE `bookings` (
  `BOOKINGS_ID` varchar(80) NOT NULL,
  `CUSTOMER_ID` varchar(100) NOT NULL,
  `ROOM_ID` varchar(80) NOT NULL,
  `CHECK_IN_DATE` date NOT NULL,
  `DESIRED_CHECK_OUT` date NOT NULL,
  `CHECK_OUT_DATE` date DEFAULT NULL,
  `COUNT` int(10) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `bookings`
--

INSERT INTO `bookings` (`BOOKINGS_ID`, `CUSTOMER_ID`, `ROOM_ID`, `CHECK_IN_DATE`, `DESIRED_CHECK_OUT`, `CHECK_OUT_DATE`, `COUNT`) VALUES
('20250417110852_85UTIM', '20250417110852_G5R8G9', '20250417110833_7AGWR9', '2025-04-17', '2025-04-17', '2025-04-17', 1),
('20250417120816_Y1N35R', '20250417120816_D4W8UU', '20250417120717_1AFA18', '2025-04-17', '2025-04-17', '2025-04-17', 0),
('20250417120852_X1SFU0', '20250417120852_R1WD51', '20250417120736_4RZPKG', '2025-04-17', '2025-04-17', '2025-04-17', 0),
('20250417161834_49E6OK', '20250417161834_EQ7QLF', '20250417120736_4RZPKG', '2025-04-17', '2025-04-17', '2025-04-17', 0),
('20250418120101_5A4TFI', '20250418120101_OPRI5S', '20250417110833_7AGWR9', '2025-04-18', '2025-04-18', '2025-04-18', 0),
('20250419210944_W01IIC', '20250419210944_Y0VCWN', '20250417110833_7AGWR9', '2025-04-19', '2025-04-19', '2025-04-23', 0),
('20250429103436_2O6BZ5', '20250429103436_O1IBJF', '20250417110833_7AGWR9', '2025-04-29', '2025-04-29', '2025-04-29', 0),
('20250429103656_YOYWGB', '20250429103656_JNZW8Q', '20250417120717_1AFA18', '2025-04-29', '2025-04-29', '2025-04-29', 0),
('20250429110118_13GQGZ', '20250429110118_1B33WM', '20250417120736_4RZPKG', '2025-04-29', '2025-04-29', '2025-04-29', 0),
('20250429134209_MDGNZ5', '20250429134209_8XVK6K', '20250417110833_7AGWR9', '2025-04-29', '2025-05-09', '2025-05-10', 0),
('20250429135711_S7WD3V', '20250429135711_ZPFRM9', '20250417110833_7AGWR9', '2025-04-29', '2025-05-10', '2025-05-02', 0),
('20250429154150_T9O8TP', '20250429154150_U47NWR', '20250417120736_4RZPKG', '2025-04-30', '2025-04-30', '2025-04-30', 1),
('20250429171419_SHATKM', '20250429171419_V13OW2', '20250417120717_1AFA18', '2025-04-30', '2025-05-10', '2025-04-30', 3),
('20250430201509_868IO3', '20250430201509_BB4OTT', '20250417110833_7AGWR9', '2025-04-30', '2025-04-30', NULL, 0);

-- --------------------------------------------------------

--
-- Table structure for table `customers`
--

CREATE TABLE `customers` (
  `CUSTOMER_ID` varchar(80) NOT NULL,
  `Names` varchar(80) NOT NULL,
  `Phone` varchar(13) NOT NULL,
  `Email` varchar(60) NOT NULL,
  `Nationality` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customers`
--

INSERT INTO `customers` (`CUSTOMER_ID`, `Names`, `Phone`, `Email`, `Nationality`) VALUES
('20250417110852_G5R8G9', 'nduwayo franK', '0780738014', 'nduwayofrank1@gmail.com', 'RWANDAN'),
('20250417120816_D4W8UU', 'nduwayo', '0780738014', 'nduwayofrank1@gmail.com', 'french'),
('20250417120852_R1WD51', 'ndwy frank', '0780738014', 'nduwayofrank1@gmail.com', 'RWANDAN'),
('20250417121314_TWOXIO', 'ndwy frank', '0780738014', 'nduwayofrank1@gmail.com', 'RWANDAN'),
('20250417161834_EQ7QLF', 'ndwy', '0780738014', 'nduwayofrank1@gmail.com', 'RWANDAN'),
('20250417162246_BR5YWZ', 'frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwanda'),
('20250418120101_OPRI5S', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandan'),
('20250419210944_Y0VCWN', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwanda'),
('20250429103436_O1IBJF', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429103656_JNZW8Q', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429103758_BCYCFF', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429105956_7AYZ6N', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429110118_1B33WM', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429134209_8XVK6K', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429135711_ZPFRM9', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429154150_U47NWR', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250429171419_V13OW2', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'rwandesse'),
('20250430201509_BB4OTT', 'nduwayo frank', '0780738014', 'nduwayofrank1@gmail.com', 'RWANDAN');

-- --------------------------------------------------------

--
-- Table structure for table `customer_service`
--

CREATE TABLE `customer_service` (
  `CUSTOMER_SERVICE_ID` varchar(80) NOT NULL,
  `CUSTOMER_ID` varchar(80) NOT NULL,
  `SERVICE` varchar(80) NOT NULL,
  `PRICE` int(10) NOT NULL,
  `DATE` date NOT NULL,
  `STATUS` varchar(20) NOT NULL DEFAULT 'P',
  `PAYED` char(1) NOT NULL DEFAULT 'N'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `department`
--

CREATE TABLE `department` (
  `DEPT_ID` varchar(80) NOT NULL,
  `DEPT_NAME` varchar(80) NOT NULL,
  `HOD` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `login`
--

CREATE TABLE `login` (
  `Login_id` varchar(80) NOT NULL,
  `User_name` varchar(80) NOT NULL,
  `Email` varchar(80) NOT NULL,
  `password` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `reservations`
--

CREATE TABLE `reservations` (
  `RESERVATIONS_ID` varchar(100) NOT NULL,
  `NAMES` varchar(100) NOT NULL,
  `PHONE` varchar(13) NOT NULL,
  `EMAIL` varchar(80) NOT NULL,
  `ROOM_NUM` int(4) NOT NULL,
  `ARRIVAL_DATE` date NOT NULL,
  `INITIAL_PAYMENT` int(9) NOT NULL,
  `DATE` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `room`
--

CREATE TABLE `room` (
  `ROOM_ID` varchar(80) NOT NULL,
  `ROOM_NUM` int(4) NOT NULL,
  `ROOM_TYPE` varchar(20) NOT NULL,
  `BOOKED` char(1) NOT NULL DEFAULT 'N',
  `PRICE` int(7) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `room`
--

INSERT INTO `room` (`ROOM_ID`, `ROOM_NUM`, `ROOM_TYPE`, `BOOKED`, `PRICE`) VALUES
('20250417110833_7AGWR9', 111, 'Suite room', 'Y', 20000),
('20250417120717_1AFA18', 115, 'Deluxe', 'N', 40000),
('20250417120736_4RZPKG', 113, 'Double room', 'N', 50000),
('20250430073124_QUVAJ7', 224, 'single', 'N', 20000),
('20250430135308_0PW3OA', 300, 'Suite', 'N', 123);

-- --------------------------------------------------------

--
-- Table structure for table `service`
--

CREATE TABLE `service` (
  `SERVICE_ID` varchar(80) NOT NULL,
  `SERVICE_NAME` varchar(100) NOT NULL,
  `DETAILS` varchar(120) NOT NULL,
  `PRICE` int(80) NOT NULL,
  `WORKER_ID` varchar(80) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- --------------------------------------------------------

--
-- Table structure for table `stock`
--

CREATE TABLE `stock` (
  `STOCK_ID` varchar(80) NOT NULL,
  `ITEM_NAME` varchar(80) NOT NULL,
  `QUANTITY` int(11) NOT NULL,
  `EXPIRY_DATE` date NOT NULL,
  `UNIT_PRICE` int(9) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `stock`
--

INSERT INTO `stock` (`STOCK_ID`, `ITEM_NAME`, `QUANTITY`, `EXPIRY_DATE`, `UNIT_PRICE`) VALUES
('20250430072524_4HH1DM', 'amashuka', 0, '2050-05-20', 40000),
('2147483647', 'towels', 0, '0000-00-00', 2000);

-- --------------------------------------------------------

--
-- Table structure for table `workers`
--

CREATE TABLE `workers` (
  `WORKER_ID` varchar(80) NOT NULL,
  `NAME` varchar(100) NOT NULL,
  `PHONE` varchar(13) NOT NULL,
  `SALARY` int(7) NOT NULL,
  `PROFESSION` varchar(80) NOT NULL,
  `EMAIL` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `workers`
--

INSERT INTO `workers` (`WORKER_ID`, `NAME`, `PHONE`, `SALARY`, `PROFESSION`, `EMAIL`) VALUES
('', 'nduwayo frank', '0780738014', 100000, 'cleaner', 'nduwayofrank1@gmail.com'),
('20250428141555_FZWHHR', 'frank', '0780738014', 20000, 'cleaner', ''),
('20250428163133_6LSKGR', 'nduwayo frank', '0780738014', 2000000, 'cleaner', 'nduwayofrank@gmail.com'),
('20250428163229_SGFHP0', 'nduwayo frank', '0780738014', 40000, 'doctor', 'nduwayo@gmail.com'),
('20250428163247_4TPSEY', 'nduwayo frank', '0780738014', 2147483647, 'ntrmentmntgmntg', 'nduwayofran1@gmail.com');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `admin`
--
ALTER TABLE `admin`
  ADD PRIMARY KEY (`Admin_ID`);

--
-- Indexes for table `bills`
--
ALTER TABLE `bills`
  ADD PRIMARY KEY (`BILLS_ID`),
  ADD KEY `CUSTOMER_ID` (`CUSTOMER_ID`),
  ADD KEY `room_id` (`room_id`);

--
-- Indexes for table `bookings`
--
ALTER TABLE `bookings`
  ADD PRIMARY KEY (`BOOKINGS_ID`),
  ADD KEY `CUSTOMER_ID` (`CUSTOMER_ID`),
  ADD KEY `ROOM_ID` (`ROOM_ID`);

--
-- Indexes for table `customers`
--
ALTER TABLE `customers`
  ADD PRIMARY KEY (`CUSTOMER_ID`);

--
-- Indexes for table `customer_service`
--
ALTER TABLE `customer_service`
  ADD PRIMARY KEY (`CUSTOMER_SERVICE_ID`),
  ADD KEY `CUSTOMER_ID` (`CUSTOMER_ID`);

--
-- Indexes for table `login`
--
ALTER TABLE `login`
  ADD KEY `email_ibfk_1` (`Email`);

--
-- Indexes for table `reservations`
--
ALTER TABLE `reservations`
  ADD PRIMARY KEY (`RESERVATIONS_ID`),
  ADD KEY `ROOM_NUM` (`ROOM_NUM`);

--
-- Indexes for table `room`
--
ALTER TABLE `room`
  ADD PRIMARY KEY (`ROOM_ID`),
  ADD UNIQUE KEY `ROOM_NUM` (`ROOM_NUM`);

--
-- Indexes for table `service`
--
ALTER TABLE `service`
  ADD PRIMARY KEY (`SERVICE_ID`),
  ADD KEY `WORKER_ID` (`WORKER_ID`);

--
-- Indexes for table `stock`
--
ALTER TABLE `stock`
  ADD PRIMARY KEY (`STOCK_ID`);

--
-- Indexes for table `workers`
--
ALTER TABLE `workers`
  ADD PRIMARY KEY (`WORKER_ID`),
  ADD UNIQUE KEY `EMAIL` (`EMAIL`),
  ADD UNIQUE KEY `EMAIL_2` (`EMAIL`),
  ADD UNIQUE KEY `EMAIL_3` (`EMAIL`);

--
-- Constraints for dumped tables
--

--
-- Constraints for table `bills`
--
ALTER TABLE `bills`
  ADD CONSTRAINT `bills_ibfk_1` FOREIGN KEY (`CUSTOMER_ID`) REFERENCES `customers` (`CUSTOMER_ID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `bills_ibfk_2` FOREIGN KEY (`room_id`) REFERENCES `room` (`ROOM_ID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `bookings`
--
ALTER TABLE `bookings`
  ADD CONSTRAINT `bookings_ibfk_1` FOREIGN KEY (`CUSTOMER_ID`) REFERENCES `customers` (`CUSTOMER_ID`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `bookings_ibfk_2` FOREIGN KEY (`ROOM_ID`) REFERENCES `room` (`ROOM_ID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `customer_service`
--
ALTER TABLE `customer_service`
  ADD CONSTRAINT `customer_service_ibfk_1` FOREIGN KEY (`CUSTOMER_ID`) REFERENCES `customers` (`CUSTOMER_ID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `login`
--
ALTER TABLE `login`
  ADD CONSTRAINT `email_ibfk_1` FOREIGN KEY (`Email`) REFERENCES `workers` (`EMAIL`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `reservations`
--
ALTER TABLE `reservations`
  ADD CONSTRAINT `reservations_ibfk_1` FOREIGN KEY (`ROOM_NUM`) REFERENCES `room` (`ROOM_NUM`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `service`
--
ALTER TABLE `service`
  ADD CONSTRAINT `service_ibfk_1` FOREIGN KEY (`WORKER_ID`) REFERENCES `workers` (`WORKER_ID`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
