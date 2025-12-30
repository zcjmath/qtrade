-- QTrade数据库初始化脚本
-- 创建数据库和用户

-- 创建数据库
CREATE DATABASE IF NOT EXISTS qtrade
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

-- 创建用户并授权
CREATE USER IF NOT EXISTS 'qtrade_user'@'localhost' IDENTIFIED BY 'qtrade123';
GRANT ALL PRIVILEGES ON qtrade.* TO 'qtrade_user'@'localhost';
FLUSH PRIVILEGES;

-- 使用qtrade数据库
USE qtrade;

-- 注意: 数据表将通过Alembic迁移自动创建
-- 此脚本仅用于初始化数据库和用户
