-- Initialize database with required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance
-- Note: SQLAlchemy will create the tables, this file is for additional optimizations

-- The tables will be created by SQLAlchemy via the db_migrate service
-- This file can be used for additional database initialization if needed
