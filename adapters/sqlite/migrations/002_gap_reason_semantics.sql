-- v2：拒答原因语义化。
-- 旧版把「短词降级后无命中」记为 DEGRADED_TIMEOUT，与真实扫描超时混淆。
-- 该值保留给真正的扫描超时（E-004），历史数据统一改为 DEGRADED_NO_HIT。
UPDATE gap_records SET reason = 'DEGRADED_NO_HIT' WHERE reason = 'DEGRADED_TIMEOUT';
