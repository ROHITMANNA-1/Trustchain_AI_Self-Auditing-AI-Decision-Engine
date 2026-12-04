CREATE DATABASE IF NOT EXISTS trustchain_ai
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Optional dedicated user for local development:
-- CREATE USER IF NOT EXISTS 'trustchain_user'@'localhost' IDENTIFIED BY 'CHANGE_ME_STRONG_PASSWORD';
-- GRANT ALL PRIVILEGES ON trustchain_ai.* TO 'trustchain_user'@'localhost';
-- FLUSH PRIVILEGES;
