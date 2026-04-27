SET NAMES utf8mb4;
START TRANSACTION;

-- 1) 按 bank_category_relation + questions 实际可见题量回填题库 question_count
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

-- 2) 对没有任何分类绑定的题库兜底为 0
UPDATE question_banks qb
LEFT JOIN bank_category_relation bcr ON qb.id = bcr.bank_id
SET qb.question_count = 0
WHERE bcr.bank_id IS NULL;

COMMIT;

-- =========================
-- 以下为校验 SQL，可单独执行查看结果
-- =========================

-- A. questions 表真实题量
SELECT COUNT(*) AS total_questions
FROM questions;

SELECT COUNT(*) AS visible_questions
FROM questions
WHERE is_visible = 1;

-- B. 每个分类下实际可见题量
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

-- C. 每个题库绑定了哪些分类，以及这些分类下实际有多少题
SELECT
    qb.id AS bank_id,
    qb.title AS bank_title,
    qb.question_count AS saved_question_count,
    c.id AS category_id,
    c.name AS category_name,
    COUNT(q.id) AS actual_visible_question_count
FROM question_banks qb
LEFT JOIN bank_category_relation bcr ON qb.id = bcr.bank_id
LEFT JOIN categories c ON c.id = bcr.category_id
LEFT JOIN questions q
    ON q.category_id = c.id
   AND q.is_visible = 1
GROUP BY qb.id, qb.title, qb.question_count, c.id, c.name
ORDER BY qb.id, c.id;

-- D. 找出“题库缓存数量”和“实际题量”不一致的题库
SELECT
    qb.id AS bank_id,
    qb.title AS bank_title,
    qb.question_count AS saved_question_count,
    COALESCE(t.actual_count, 0) AS actual_visible_question_count
FROM question_banks qb
LEFT JOIN (
    SELECT
        bcr.bank_id,
        COUNT(q.id) AS actual_count
    FROM bank_category_relation bcr
    LEFT JOIN questions q
        ON q.category_id = bcr.category_id
       AND q.is_visible = 1
    GROUP BY bcr.bank_id
) t ON qb.id = t.bank_id
WHERE qb.question_count <> COALESCE(t.actual_count, 0)
ORDER BY qb.id;

-- E. 看每个岗位当前有多少题
SELECT
    jr.code AS job_role_code,
    jr.name AS job_role_name,
    COUNT(q.id) AS visible_question_count
FROM job_roles jr
LEFT JOIN questions q
    ON q.primary_job_role_id = jr.id
   AND q.is_visible = 1
GROUP BY jr.id, jr.code, jr.name
ORDER BY jr.id;
