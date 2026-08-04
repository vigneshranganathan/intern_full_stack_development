-- Run as: sudo mysql -u root -p < deploy/mysql_setup.sql
-- Creates the database and a dedicated application user.
-- Replace 'change-this-password' with the same value used in .env (DB_PASSWORD).

CREATE DATABASE IF NOT EXISTS electrical_qa_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'electrical_qa_user'@'localhost'
    IDENTIFIED BY 'change-this-password';

GRANT ALL PRIVILEGES ON electrical_qa_db.* TO 'electrical_qa_user'@'localhost';

FLUSH PRIVILEGES;
