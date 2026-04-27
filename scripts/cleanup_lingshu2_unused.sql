-- Lingshu database cleanup for lingshu2.sql
-- Date: 2026-04-16
--
-- Purpose:
-- 1. Remove obsolete local knowledge-base tables that are no longer used by the current backend.
-- 2. Clear runtime/test data from the dump, such as mock AI interviews, invalid answers, favorites,
--    practice history, login/search traces, and demo community answers.
-- 3. Repair seed dictionary data that was corrupted as "????".
-- 4. Recalculate denormalized counters after cleanup.
--
-- Recommended usage:
--   1. Back up the target database first.
--   2. Import lingshu2.sql if you need a fresh schema + seed data.
--   3. Run this cleanup script against the same database.

SET NAMES utf8mb4;
SET SQL_SAFE_UPDATES = 0;
SET FOREIGN_KEY_CHECKS = 0;

-- ---------------------------------------------------------------------------
-- 1. Drop obsolete structures
-- ---------------------------------------------------------------------------
-- These local knowledge-base tables belong to the old in-database knowledge-base
-- implementation. The current project has moved away from those entities/services.
DROP TABLE IF EXISTS `excellent_answer_examples`;
DROP TABLE IF EXISTS `knowledge_chunks`;
DROP TABLE IF EXISTS `knowledge_documents`;

-- ---------------------------------------------------------------------------
-- 2. Clear volatile/test data
-- ---------------------------------------------------------------------------
-- AI interview runtime data: contains test sessions and invalid answers such as
-- "你好", "python", "测试", and other non-production records.
DELETE FROM `ai_interview_answers`;
DELETE FROM `ai_interview_assessments`;
DELETE FROM `user_interview_history`;
DELETE FROM `ai_interview_questions`;
DELETE FROM `ai_interviews`;

-- User generated/runtime traces. Keep the structures because the backend still
-- reads/writes them, but clear the dump data so the project starts cleanly.
DELETE FROM `user_growth_snapshots`;
DELETE FROM `user_practice_history`;
DELETE FROM `user_favorites`;
DELETE FROM `user_job_profiles`;
DELETE FROM `search_history`;
DELETE FROM `verification_codes`;
DELETE FROM `login_records`;
DELETE FROM `messages`;
DELETE FROM `like_records`;
DELETE FROM `comments`;
DELETE FROM `answers`;

-- Keep only the administrator seed account. Demo users had random avatars,
-- corrupted nicknames, and runtime history.
DELETE FROM `users` WHERE `id` <> 1;

-- Reset auto-increment values for cleared tables.
ALTER TABLE `ai_interview_answers` AUTO_INCREMENT = 1;
ALTER TABLE `ai_interview_assessments` AUTO_INCREMENT = 1;
ALTER TABLE `user_interview_history` AUTO_INCREMENT = 1;
ALTER TABLE `ai_interview_questions` AUTO_INCREMENT = 1;
ALTER TABLE `ai_interviews` AUTO_INCREMENT = 1;
ALTER TABLE `user_growth_snapshots` AUTO_INCREMENT = 1;
ALTER TABLE `user_practice_history` AUTO_INCREMENT = 1;
ALTER TABLE `user_favorites` AUTO_INCREMENT = 1;
ALTER TABLE `user_job_profiles` AUTO_INCREMENT = 1;
ALTER TABLE `search_history` AUTO_INCREMENT = 1;
ALTER TABLE `verification_codes` AUTO_INCREMENT = 1;
ALTER TABLE `login_records` AUTO_INCREMENT = 1;
ALTER TABLE `messages` AUTO_INCREMENT = 1;
ALTER TABLE `like_records` AUTO_INCREMENT = 1;
ALTER TABLE `comments` AUTO_INCREMENT = 1;
ALTER TABLE `answers` AUTO_INCREMENT = 1;
ALTER TABLE `users` AUTO_INCREMENT = 2;

-- ---------------------------------------------------------------------------
-- 3. Repair corrupted seed data
-- ---------------------------------------------------------------------------
UPDATE `users`
SET
  `nickname` = '管理员',
  `avatar` = NULL,
  `last_login_time` = NULL,
  `last_login_ip` = NULL,
  `login_count` = 0,
  `points` = 0,
  `level` = 1,
  `experience` = 0,
  `target_job_role_id` = NULL,
  `experience_level` = NULL,
  `preferred_company_type` = NULL,
  `resume_summary` = NULL,
  `latest_overall_score` = 0.00,
  `latest_job_match_score` = 0.00,
  `update_time` = NOW()
WHERE `id` = 1;

UPDATE `tags`
SET `name` = CASE `id`
    WHEN 1 THEN 'Java'
    WHEN 2 THEN 'Python'
    WHEN 3 THEN 'JavaScript'
    WHEN 4 THEN 'C++'
    WHEN 5 THEN '算法'
    WHEN 6 THEN '数据结构'
    WHEN 7 THEN '数据库'
    WHEN 8 THEN '计算机网络'
    ELSE `name`
  END,
  `description` = CASE `id`
    WHEN 1 THEN 'Java 语言与后端开发'
    WHEN 2 THEN 'Python 语言与工程实践'
    WHEN 3 THEN 'JavaScript 与前端开发'
    WHEN 4 THEN 'C++ 语言基础'
    WHEN 5 THEN '算法与复杂度'
    WHEN 6 THEN '数组、链表、树、图等常见数据结构'
    WHEN 7 THEN '关系型数据库、SQL 与存储优化'
    WHEN 8 THEN 'TCP/IP、HTTP 与网络通信'
    ELSE `description`
  END;

UPDATE `question_banks`
SET `title` = CASE `id`
    WHEN 1 THEN 'Java 基础题库'
    WHEN 2 THEN 'Spring Boot 题库'
    WHEN 3 THEN 'MySQL 题库'
    WHEN 4 THEN 'Redis 题库'
    WHEN 5 THEN 'Spring Cloud 题库'
    WHEN 6 THEN '操作系统题库'
    WHEN 7 THEN '计算机网络题库'
    WHEN 8 THEN '数据库题库'
    WHEN 9 THEN '算法题库'
    WHEN 10 THEN '数据结构题库'
    ELSE `title`
  END,
  `description` = CASE `id`
    WHEN 1 THEN 'Java 语言基础、集合、并发与 JVM 高频题'
    WHEN 2 THEN 'Spring Boot 自动配置、Web 开发与工程实践'
    WHEN 3 THEN 'MySQL 索引、事务、锁与性能优化'
    WHEN 4 THEN 'Redis 数据结构、缓存设计与高可用'
    WHEN 5 THEN 'Spring Cloud 微服务治理与分布式系统基础'
    WHEN 6 THEN '进程线程、内存管理、IO 与系统调度'
    WHEN 7 THEN 'TCP/IP、HTTP、HTTPS 与网络排障'
    WHEN 8 THEN '数据库设计、SQL、NoSQL 与事务一致性'
    WHEN 9 THEN '复杂度分析、常见算法与编码思路'
    WHEN 10 THEN '数组、链表、栈、队列、树、图等基础结构'
    ELSE `description`
  END,
  `updated_at` = NOW();

UPDATE `papers`
SET `title` = CASE `id`
    WHEN 1 THEN '前端基础综合卷'
    WHEN 2 THEN '后端基础综合卷'
    WHEN 3 THEN '算法与数据结构卷'
    WHEN 4 THEN '系统设计与 DevOps 综合卷'
    WHEN 5 THEN 'JavaScript 专项卷'
    WHEN 6 THEN 'Vue 3 专项卷'
    WHEN 7 THEN 'React 专项卷'
    WHEN 8 THEN '数据库专项卷'
    WHEN 9 THEN 'Web 安全专项卷'
    WHEN 10 THEN 'DevOps 专项卷'
    ELSE `title`
  END,
  `description` = CASE `id`
    WHEN 1 THEN '覆盖 HTML、CSS、JavaScript 与 Vue 的前端基础能力'
    WHEN 2 THEN '覆盖 Java、Python、Node.js 与接口设计基础'
    WHEN 3 THEN '覆盖常见数据结构、算法复杂度与编码思路'
    WHEN 4 THEN '覆盖系统设计、部署发布与工程实践'
    WHEN 5 THEN '聚焦 JavaScript 基础、ES6+ 与异步编程'
    WHEN 6 THEN '聚焦 Vue 3、Composition API 与组件设计'
    WHEN 7 THEN '聚焦 React、Hooks 与状态管理'
    WHEN 8 THEN '覆盖 SQL、NoSQL、索引优化与事务'
    WHEN 9 THEN '覆盖 Web 安全、鉴权、常见漏洞与防护'
    WHEN 10 THEN '覆盖 CI/CD、容器化、部署与监控'
    ELSE `description`
  END,
  `updated_at` = NOW();

-- Remove usage counters that came from the old dump runtime.
UPDATE `questions`
SET
  `mark_count` = 0,
  `share_count` = 0,
  `browse_count` = 0,
  `last_browse_time` = NULL,
  `view_count` = 0,
  `like_count` = 0,
  `submit_count` = 0,
  `accept_count` = 0,
  `accept_rate` = 0.00;

-- ---------------------------------------------------------------------------
-- 4. Recalculate denormalized counters
-- ---------------------------------------------------------------------------
UPDATE `categories` c
SET `question_count` = (
  SELECT COUNT(*)
  FROM `questions` q
  WHERE q.`category_id` = c.`id` AND q.`is_visible` = 1
);

UPDATE `tags` t
SET `question_count` = (
  SELECT COUNT(*)
  FROM `question_tags` qt
  JOIN `questions` q ON q.`id` = qt.`question_id`
  WHERE qt.`tag_id` = t.`id` AND q.`is_visible` = 1
);

UPDATE `question_banks` qb
SET `question_count` = (
  SELECT COUNT(DISTINCT q.`id`)
  FROM `bank_category_relation` bcr
  JOIN `questions` q ON q.`category_id` = bcr.`category_id`
  WHERE bcr.`bank_id` = qb.`id` AND q.`is_visible` = 1
);

UPDATE `papers` p
SET `question_count` = (
  SELECT COUNT(*)
  FROM `paper_questions` pq
  JOIN `questions` q ON q.`id` = pq.`question_id`
  WHERE pq.`paper_id` = p.`id` AND q.`is_visible` = 1
);

SET FOREIGN_KEY_CHECKS = 1;
SET SQL_SAFE_UPDATES = 1;

-- Quick verification summary.
SELECT 'ai_interviews' AS table_name, COUNT(*) AS rows_left FROM `ai_interviews`
UNION ALL SELECT 'ai_interview_answers', COUNT(*) FROM `ai_interview_answers`
UNION ALL SELECT 'answers', COUNT(*) FROM `answers`
UNION ALL SELECT 'user_favorites', COUNT(*) FROM `user_favorites`
UNION ALL SELECT 'user_practice_history', COUNT(*) FROM `user_practice_history`
UNION ALL SELECT 'users', COUNT(*) FROM `users`
UNION ALL SELECT 'questions', COUNT(*) FROM `questions`;
