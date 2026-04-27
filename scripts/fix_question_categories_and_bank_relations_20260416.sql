SET NAMES utf8mb4;
START TRANSACTION;

-- =========================
-- 1) 修正本轮新增多岗位题包的 category_id
-- 当前 lingshu4.sql categories:
-- 1 算法 / 2 Java / 3 Python / 4 前端 / 5 后端 / 6 数据库 / 7 操作系统 / 8 计算机网络
-- =========================

UPDATE questions
SET category_id = 4
WHERE JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.phase')) = 'EXPANSION_2026_04_16'
  AND JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.roleCode')) = 'frontend';

UPDATE questions
SET category_id = 3
WHERE JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.phase')) = 'EXPANSION_2026_04_16'
  AND JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.roleCode')) = 'python';

UPDATE questions
SET category_id = 1
WHERE JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.phase')) = 'EXPANSION_2026_04_16'
  AND JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.roleCode')) = 'algorithm';

UPDATE questions
SET category_id = 2
WHERE JSON_UNQUOTE(JSON_EXTRACT(metadata, '$.source')) = 'MD_CONVERTED'
  AND primary_job_role_id = (SELECT id FROM job_roles WHERE code = 'java_backend' LIMIT 1);

-- =========================
-- 2) 清理并重建题库与分类的绑定关系
-- 说明：当前题库页按分类查题，所以这里必须和 categories 真实含义一致
-- =========================

DELETE FROM bank_category_relation
WHERE bank_id IN (1,2,3,4,5,6,7,8,9,10);

INSERT INTO bank_category_relation (bank_id, category_id, created_at) VALUES
-- Java / 后端方向
(1, 2, NOW()), -- Java 基础题库 -> Java
(2, 2, NOW()), -- Spring Boot 题库 -> Java
(2, 5, NOW()), -- Spring Boot 题库 -> 后端
(5, 2, NOW()), -- Spring Cloud 题库 -> Java
(5, 5, NOW()), -- Spring Cloud 题库 -> 后端

-- 数据库方向
(3, 6, NOW()), -- MySQL 题库 -> 数据库
(4, 6, NOW()), -- Redis 题库 -> 数据库
(8, 6, NOW()), -- 数据库题库 -> 数据库

-- 计算机基础
(6, 7, NOW()), -- 操作系统题库 -> 操作系统
(7, 8, NOW()), -- 计算机网络题库 -> 计算机网络

-- 算法 / 数据结构
(9, 1, NOW()), -- 算法题库 -> 算法
(10, 1, NOW()); -- 数据结构题库 -> 算法（当前库里无独立数据结构分类，先归并到算法）

-- =========================
-- 3) 回填题库 question_count
-- =========================

UPDATE question_banks qb
JOIN (
    SELECT
        bcr.bank_id,
        COUNT(q.id) AS cnt
    FROM bank_category_relation bcr
    LEFT JOIN questions q
        ON q.category_id = bcr.category_id
       AND q.is_visible = 1
    GROUP BY bcr.bank_id
) t ON qb.id = t.bank_id
SET qb.question_count = t.cnt;

UPDATE question_banks qb
LEFT JOIN bank_category_relation bcr ON qb.id = bcr.bank_id
SET qb.question_count = 0
WHERE bcr.bank_id IS NULL;

COMMIT;

-- =========================
-- 4) 校验
-- =========================

SELECT
    c.id AS category_id,
    c.name AS category_name,
    COUNT(q.id) AS visible_question_count
FROM categories c
LEFT JOIN questions q
    ON q.category_id = c.id
   AND q.is_visible = 1
GROUP BY c.id, c.name
ORDER BY c.id;

SELECT
    qb.id AS bank_id,
    qb.title AS bank_title,
    qb.question_count AS saved_question_count,
    GROUP_CONCAT(DISTINCT c.name ORDER BY c.id SEPARATOR '、') AS mapped_categories
FROM question_banks qb
LEFT JOIN bank_category_relation bcr ON qb.id = bcr.bank_id
LEFT JOIN categories c ON c.id = bcr.category_id
GROUP BY qb.id, qb.title, qb.question_count
ORDER BY qb.id;
