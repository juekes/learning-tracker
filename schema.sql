-- ============================================================
-- 数据分析师学习监督系统 - MySQL 数据库初始化脚本
-- 使用方法：mysql -u root -p < schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS learning_tracker
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE learning_tracker;

-- 用户状态表（单行记录，id=1）
CREATE TABLE IF NOT EXISTS user_state (
  id INT PRIMARY KEY DEFAULT 1,
  xp INT DEFAULT 0,
  streak INT DEFAULT 0,
  last_study_date DATE NULL,
  total_pomodoros INT DEFAULT 0,
  total_hours DECIMAL(10,2) DEFAULT 0.00,
  current_mode VARCHAR(10) DEFAULT 'full',
  current_week INT DEFAULT 1,
  theme VARCHAR(10) DEFAULT 'dark',
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 任务完成记录
CREATE TABLE IF NOT EXISTS tasks (
  id INT AUTO_INCREMENT PRIMARY KEY,
  task_id VARCHAR(30) UNIQUE NOT NULL,
  done BOOLEAN DEFAULT FALSE,
  done_at DATE NULL,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_task_id (task_id)
) ENGINE=InnoDB;

-- 每日番茄钟日志
CREATE TABLE IF NOT EXISTS pomodoro_log (
  id INT AUTO_INCREMENT PRIMARY KEY,
  log_date DATE NOT NULL,
  count INT DEFAULT 0,
  UNIQUE KEY uk_pomo_date (log_date)
) ENGINE=InnoDB;

-- 每日学习日志
CREATE TABLE IF NOT EXISTS daily_log (
  id INT AUTO_INCREMENT PRIMARY KEY,
  log_date DATE NOT NULL,
  mode VARCHAR(10) DEFAULT 'full',
  pomos INT DEFAULT 0,
  tasks_done INT DEFAULT 0,
  hours DECIMAL(5,2) DEFAULT 0.00,
  UNIQUE KEY uk_daily_date (log_date)
) ENGINE=InnoDB;

-- 学习笔记
CREATE TABLE IF NOT EXISTS journal_entries (
  id INT AUTO_INCREMENT PRIMARY KEY,
  entry_date DATE NOT NULL,
  content TEXT,
  tags JSON NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 成就徽章
CREATE TABLE IF NOT EXISTS achievements (
  id INT AUTO_INCREMENT PRIMARY KEY,
  achievement_key VARCHAR(50) UNIQUE NOT NULL,
  unlocked BOOLEAN DEFAULT FALSE,
  unlocked_at DATE NULL,
  INDEX idx_ach_key (achievement_key)
) ENGINE=InnoDB;

-- 时间冲突标记
CREATE TABLE IF NOT EXISTS conflict_tags (
  id INT AUTO_INCREMENT PRIMARY KEY,
  tag_date DATE NOT NULL,
  tag VARCHAR(20) NOT NULL,
  UNIQUE KEY uk_conflict_date (tag_date)
) ENGINE=InnoDB;

-- 插入默认用户状态（如果不存在）
INSERT IGNORE INTO user_state (id) VALUES (1);

-- 完成
SELECT '✅ 数据库 learning_tracker 和所有表已创建成功！' AS status;
SHOW TABLES;
