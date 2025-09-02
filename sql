CREATE DATABASE IF NOT EXISTS car_rental
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_general_ci;
USE car_rental;

-- users
CREATE TABLE IF NOT EXISTS users (
  id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  username      VARCHAR(64) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('customer','admin') NOT NULL DEFAULT 'customer',
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- cars
CREATE TABLE IF NOT EXISTS cars (
  id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  make        VARCHAR(64)  NOT NULL,
  model       VARCHAR(64)  NOT NULL,
  year        SMALLINT     NOT NULL,
  mileage     INT UNSIGNED NOT NULL DEFAULT 0,
  available   TINYINT(1)   NOT NULL DEFAULT 1,
  min_days    INT UNSIGNED NOT NULL DEFAULT 1,
  max_days    INT UNSIGNED NOT NULL DEFAULT 30,
  base_price  DECIMAL(10,2) NOT NULL,  -- 每日基础价
  created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_available (available),
  INDEX idx_make_model (make, model)
) ENGINE=InnoDB;

-- rentals
CREATE TABLE IF NOT EXISTS rentals (
  id         BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id    BIGINT UNSIGNED NOT NULL,
  car_id     BIGINT UNSIGNED NOT NULL,
  start_date DATE NOT NULL,
  end_date   DATE NOT NULL,
  total_fee  DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  status     ENUM('pending','approved','rejected') NOT NULL DEFAULT 'pending',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_rentals_user  FOREIGN KEY (user_id) REFERENCES users(id)  ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT fk_rentals_car   FOREIGN KEY (car_id)  REFERENCES cars(id)   ON DELETE RESTRICT ON UPDATE CASCADE,
  INDEX idx_rental_status (status),
  INDEX idx_rental_car_dates (car_id, start_date, end_date)
) ENGINE=InnoDB;

INSERT INTO `car_rental`.`users` (`id`, `username`, `password_hash`, `role`, `created_at`) VALUES (1, 'admin', '$2b$12$abcdefghijklmnopqrstuv', 'admin', '2025-09-01 16:09:34');
INSERT INTO `car_rental`.`users` (`id`, `username`, `password_hash`, `role`, `created_at`) VALUES (2, 'ray', 'scrypt:32768:8:1$UyKgoAhJpJLSGfPn$19dc91419537dd5acadb1a8e4c9e2e7314e7c01115357e28d2f03462b09da2bee4c063fed911f6a78531e71a1f7de05663623f91583f87f5c43f7fdf83fcdd79', 'admin', '2025-09-01 16:17:55');
INSERT INTO `car_rental`.`users` (`id`, `username`, `password_hash`, `role`, `created_at`) VALUES (3, 'tom', 'scrypt:32768:8:1$pTHIhz5xElRJlqzH$58182993f9d68223b76dc92c9d1583aaf1d9e797962969144fcb31d78dc9b648fff7aa0d1acd1ded331c5dc90125878170fe4339df3257dc695ddb11424877e9', 'customer', '2025-09-02 16:28:58');


INSERT INTO `car_rental`.`cars` (`id`, `make`, `model`, `year`, `mileage`, `available`, `min_days`, `max_days`, `base_price`, `created_at`) VALUES (1, 'Toyota', 'Corolla', 2020, 35000, 1, 1, 30, 60.00, '2025-09-01 16:09:34');
INSERT INTO `car_rental`.`cars` (`id`, `make`, `model`, `year`, `mileage`, `available`, `min_days`, `max_days`, `base_price`, `created_at`) VALUES (2, 'Honda', 'Civic', 2019, 42000, 0, 1, 30, 58.00, '2025-09-01 16:09:34');
INSERT INTO `car_rental`.`cars` (`id`, `make`, `model`, `year`, `mileage`, `available`, `min_days`, `max_days`, `base_price`, `created_at`) VALUES (3, 'benci', 'A', 7, 100000, 1, 1, 150, 20.00, '2025-09-02 16:30:41');
INSERT INTO `car_rental`.`cars` (`id`, `make`, `model`, `year`, `mileage`, `available`, `min_days`, `max_days`, `base_price`, `created_at`) VALUES (4, 'BMW', '3', 5, 8000, 1, 30, 180, 15.00, '2025-09-02 16:31:08');


INSERT INTO `car_rental`.`rentals` (`id`, `user_id`, `car_id`, `start_date`, `end_date`, `total_fee`, `status`, `created_at`) VALUES (1, 2, 2, '2025-09-01', '2025-09-16', 828.24, 'approved', '2025-09-01 21:07:02');
INSERT INTO `car_rental`.`rentals` (`id`, `user_id`, `car_id`, `start_date`, `end_date`, `total_fee`, `status`, `created_at`) VALUES (2, 3, 1, '2025-09-02', '2025-09-27', 1397.40, 'pending', '2025-09-02 16:29:28');
