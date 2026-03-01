CREATE TABLE IF NOT EXISTS metrics (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    cpu_percent REAL,
    disk_free_gb REAL,
    ram_used_percent REAL,
    net_tx_bytes BIGINT,
    net_rx_bytes BIGINT,
    process_count INTEGER,
    load_avg_1m REAL,
    swap_used_percent REAL,
    uptime_seconds INTEGER
);