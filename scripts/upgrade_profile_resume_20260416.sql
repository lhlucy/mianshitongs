-- 个人信息与简历上传能力升级脚本
-- 在导入 lingshu3.sql 后执行；重复执行时会跳过已存在的表结构。

SET @add_target_city = (
    SELECT IF(
        COUNT(*) = 0,
        'ALTER TABLE users ADD COLUMN target_city VARCHAR(100) NULL COMMENT ''意向城市'' AFTER preferred_company_type',
        'SELECT 1'
    )
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'target_city'
);
PREPARE stmt FROM @add_target_city;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @add_expected_salary = (
    SELECT IF(
        COUNT(*) = 0,
        'ALTER TABLE users ADD COLUMN expected_salary VARCHAR(100) NULL COMMENT ''期望薪资'' AFTER target_city',
        'SELECT 1'
    )
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users' AND COLUMN_NAME = 'expected_salary'
);
PREPARE stmt FROM @add_expected_salary;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

CREATE TABLE IF NOT EXISTS user_resumes (
    id BIGINT PRIMARY KEY AUTO_INCREMENT COMMENT '简历ID',
    user_id BIGINT NOT NULL COMMENT '用户ID',
    file_name VARCHAR(255) NOT NULL COMMENT '存储文件名',
    original_file_name VARCHAR(255) NOT NULL COMMENT '原始文件名',
    file_url VARCHAR(500) NOT NULL COMMENT '文件访问地址',
    file_type VARCHAR(50) NULL COMMENT '文件类型',
    file_size BIGINT NULL COMMENT '文件大小',
    content MEDIUMTEXT NULL COMMENT '解析出的简历文本',
    summary TEXT NULL COMMENT '简历摘要',
    intention_job VARCHAR(100) NULL COMMENT '意向岗位',
    recruitment_type VARCHAR(50) NULL COMMENT '招聘类型',
    intention_city VARCHAR(100) NULL COMMENT '意向城市',
    expected_salary VARCHAR(100) NULL COMMENT '期望薪资',
    parsed_at DATETIME NULL COMMENT '解析时间',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_resumes_user_id (user_id),
    INDEX idx_user_resumes_created_at (created_at),
    CONSTRAINT fk_user_resumes_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户简历表';
