-- =============================================================
-- 为 items 表添加最新价格字段
-- 执行：psql -f release/sql/alter_add_price_fields.sql
-- =============================================================

-- 添加国际服价格字段
ALTER TABLE items ADD COLUMN IF NOT EXISTS price_chaos_en DOUBLE PRECISION;
ALTER TABLE items ADD COLUMN IF NOT EXISTS price_divine_en DOUBLE PRECISION;

-- 添加国服价格字段
ALTER TABLE items ADD COLUMN IF NOT EXISTS price_chaos_cn DOUBLE PRECISION;
ALTER TABLE items ADD COLUMN IF NOT EXISTS price_divine_cn DOUBLE PRECISION;

-- 添加字段注释
COMMENT ON COLUMN items.price_chaos_en IS '国际服(en)最新混沌石价格';
COMMENT ON COLUMN items.price_divine_en IS '国际服(en)最新神圣石价格';
COMMENT ON COLUMN items.price_chaos_cn IS '国服(cn)最新混沌石价格';
COMMENT ON COLUMN items.price_divine_cn IS '国服(cn)最新神圣石价格';