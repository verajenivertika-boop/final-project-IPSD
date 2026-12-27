CREATE TABLE IF NOT EXISTS public.earthquake_facts (
    event_id TEXT PRIMARY KEY,
    magnitude DOUBLE PRECISION,
    location TEXT,
    event_time TIMESTAMPTZ,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    depth_km DOUBLE PRECISION,
    tsunami INTEGER,
    alert TEXT,
    magnitude_tier TEXT,
    depth_zone TEXT,
    utc_date DATE,
    utc_hour INTEGER,
    day_of_week TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.etl_audit (
    id BIGSERIAL PRIMARY KEY,
    process_name TEXT,
    process_status TEXT,
    total_raw BIGINT,
    total_clean BIGINT,
    total_rejected BIGINT,
    executed_at TIMESTAMPTZ DEFAULT NOW()
);
