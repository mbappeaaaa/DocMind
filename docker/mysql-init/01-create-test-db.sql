-- MySQL 首次初始化：集成测试库 + docpaws 用户授权（仅 volume 首次创建时执行）
CREATE DATABASE IF NOT EXISTS docpaws_test
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON docpaws_test.* TO 'docpaws'@'%';
FLUSH PRIVILEGES;
