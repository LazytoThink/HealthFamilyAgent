-- 修复 user_profile 表的主键自增问题
-- 使用方法：mysql -u root -p healthoney < fix_user_profile_table.sql

-- 1. 删除主键约束
ALTER TABLE user_profile DROP PRIMARY KEY;

-- 2. 重新添加主键并设置为自增
ALTER TABLE user_profile ADD PRIMARY KEY (user_profile_id);
ALTER TABLE user_profile MODIFY user_profile_id INT AUTO_INCREMENT;

-- 3. 确保 updated_at 字段有默认值
ALTER TABLE user_profile MODIFY updated_at TIMESTAMP NULL DEFAULT NULL;

-- 4. 显示表结构确认修改
DESCRIBE user_profile;
