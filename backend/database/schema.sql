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