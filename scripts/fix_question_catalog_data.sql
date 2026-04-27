UPDATE categories SET slug = CONCAT('tmp-category-', id);

UPDATE categories
SET name = '算法',
    slug = 'algorithm',
    description = '算法与数据结构相关面试题',
    sort_order = 1,
    is_visible = 1
WHERE id = 1;

UPDATE categories
SET name = 'Java',
    slug = 'java',
    description = 'Java 基础、并发、JVM、框架相关面试题',
    sort_order = 2,
    is_visible = 1
WHERE id = 2;

UPDATE categories
SET name = 'Python',
    slug = 'python',
    description = 'Python 基础、工程化与后端开发相关面试题',
    sort_order = 3,
    is_visible = 1
WHERE id = 3;

UPDATE categories
SET name = '前端',
    slug = 'frontend',
    description = 'HTML、CSS、JavaScript 与前端工程化相关面试题',
    sort_order = 4,
    is_visible = 1
WHERE id = 4;

UPDATE categories
SET name = '后端',
    slug = 'backend',
    description = '后端架构、接口设计与服务治理相关面试题',
    sort_order = 5,
    is_visible = 1
WHERE id = 5;

UPDATE categories
SET name = '数据库',
    slug = 'database',
    description = 'MySQL、Redis 与数据库设计优化相关面试题',
    sort_order = 6,
    is_visible = 1
WHERE id = 6;

UPDATE categories
SET name = '操作系统',
    slug = 'operating-system',
    description = '进程线程、内存管理与系统调度相关面试题',
    sort_order = 7,
    is_visible = 1
WHERE id = 7;

UPDATE categories
SET name = '计算机网络',
    slug = 'computer-network',
    description = 'TCP/IP、HTTP 与网络排障相关面试题',
    sort_order = 8,
    is_visible = 1
WHERE id = 8;

UPDATE questions
SET is_visible = 0,
    updated_at = NOW()
WHERE id <= 13;

UPDATE categories c
LEFT JOIN (
    SELECT category_id, COUNT(*) AS visible_count
    FROM questions
    WHERE is_visible = 1
      AND category_id IS NOT NULL
    GROUP BY category_id
) q ON c.id = q.category_id
SET c.question_count = COALESCE(q.visible_count, 0);
