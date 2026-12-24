-- v3：作品级 CTS URN 前缀入库，解除展示层对单本书的硬编码。
-- 新库先执行基线 schema.sql（无这三列），再按版本顺序应用本迁移，保证新旧库结构一致。
ALTER TABLE works ADD COLUMN urn_namespace TEXT NOT NULL DEFAULT 'textimonium';
ALTER TABLE works ADD COLUMN urn_textgroup TEXT NOT NULL DEFAULT '';
ALTER TABLE works ADD COLUMN urn_work TEXT NOT NULL DEFAULT '';

-- 回填 V0.1 已入库示例作品；其余作品按 work_id 派生默认前缀。
UPDATE works
SET urn_textgroup = CASE WHEN work_id = 'confucian_analects' THEN 'analects' ELSE work_id END,
    urn_work = work_id
WHERE urn_textgroup = '';
