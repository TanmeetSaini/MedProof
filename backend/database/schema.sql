CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE drugs (
    drug_id SERIAL,
    brand_name TEXT NOT NULL,
    generic_name TEXT NOT NULL,
    set_id TEXT NOT NULL UNIQUE,
    PRIMARY KEY (drug_id)
);

CREATE TABLE label_sections (
    section_id SERIAL,
    drug_id INT NOT NULL,
    section_name TEXT NOT NULL,
    section_text TEXT NOT NULL,
    PRIMARY KEY (section_id),
    FOREIGN KEY (drug_id) REFERENCES drugs (drug_id) ON DELETE CASCADE,
    UNIQUE (drug_id, section_name)
);

CREATE TABLE chunks (
    chunk_id SERIAL,
    section_id INT NOT NULL,
    chunk_text TEXT NOT NULL,
    embedding vector(384) NOT NULL,
    PRIMARY KEY (chunk_id),
    FOREIGN KEY (section_id) REFERENCES label_sections (section_id) ON DELETE CASCADE
);

CREATE TABLE claim_checks (
    check_id SERIAL,
    drug_id INT,
    claim_text TEXT NOT NULL,
    verdict TEXT NOT NULL,
    chunk_id INT,
    quote TEXT,
    explanation TEXT NOT NULL,
    response_time_ms INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    PRIMARY KEY (check_id),
    FOREIGN KEY (drug_id) REFERENCES drugs (drug_id) ON DELETE SET NULL,
    FOREIGN KEY (chunk_id) REFERENCES chunks (chunk_id) ON DELETE SET NULL,
    CHECK (verdict IN ('Supported by label', 'Contradicted by label', 'Not enough label evidence'))
);

CREATE INDEX chunks_section_id_idx ON chunks (section_id);

ALTER TABLE chunks ADD COLUMN search_text tsvector
    GENERATED ALWAYS AS (to_tsvector('english', chunk_text)) STORED;

CREATE INDEX chunks_search_idx ON chunks USING GIN (search_text);