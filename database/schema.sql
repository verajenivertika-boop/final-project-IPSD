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

CREATE TABLE IF NOT EXISTS public.earthquake_rejected (
    id BIGSERIAL PRIMARY KEY,
    event_id TEXT,
    magnitude DOUBLE PRECISION,
    location TEXT,
    event_time TIMESTAMPTZ,
    longitude DOUBLE PRECISION,
    latitude DOUBLE PRECISION,
    depth_km DOUBLE PRECISION,
    tsunami INTEGER,
    alert TEXT,
    rejection_reason TEXT,
    rejected_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.magnitude_summary (
    magnitude_tier TEXT PRIMARY KEY,
    total_earthquakes BIGINT NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.depth_summary (
    depth_zone TEXT PRIMARY KEY,
    total_earthquakes BIGINT NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.daily_summary (
    utc_date DATE PRIMARY KEY,
    total_earthquakes BIGINT NOT NULL,
    average_magnitude DOUBLE PRECISION,
    maximum_magnitude DOUBLE PRECISION,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.hourly_summary (
    utc_date DATE NOT NULL,
    utc_hour INTEGER NOT NULL,
    total_earthquakes BIGINT NOT NULL,
    average_magnitude DOUBLE PRECISION,
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (utc_date, utc_hour)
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
