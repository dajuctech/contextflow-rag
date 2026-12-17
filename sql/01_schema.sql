CREATE TABLE roles (id VARCHAR(32) PRIMARY KEY);
CREATE TABLE users (
    id VARCHAR(64) PRIMARY KEY,
    role VARCHAR(32) NOT NULL,
    token_hash CHAR(64) NULL UNIQUE,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    FOREIGN KEY (role) REFERENCES roles(id)
);
CREATE TABLE knowledge_bases (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    visibility VARCHAR(16) NOT NULL DEFAULT 'internal',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE document_permissions (
    knowledge_base_id VARCHAR(64) NOT NULL,
    role VARCHAR(32) NOT NULL,
    can_read BOOLEAN NOT NULL DEFAULT TRUE,
    can_write BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (knowledge_base_id, role),
    FOREIGN KEY (knowledge_base_id) REFERENCES knowledge_bases(id),
    FOREIGN KEY (role) REFERENCES roles(id)
);
CREATE TABLE documents (
    id VARCHAR(64) PRIMARY KEY,
    knowledge_base_id VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_type VARCHAR(16) NOT NULL,
    category VARCHAR(64) NULL,
    language VARCHAR(16) NOT NULL DEFAULT 'en',
    content_hash CHAR(64) NULL,
    version INT NOT NULL DEFAULT 0,
    status VARCHAR(16) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_documents_hash (knowledge_base_id, content_hash),
    INDEX idx_documents_kb_status (knowledge_base_id, status),
    FOREIGN KEY (knowledge_base_id) REFERENCES knowledge_bases(id)
);
CREATE TABLE document_chunks (
    id VARCHAR(96) PRIMARY KEY,
    document_id VARCHAR(64) NOT NULL,
    document_version INT NOT NULL,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(384) NULL,
    page_number INT NULL,
    section VARCHAR(255) NULL,
    source_record_id VARCHAR(128) NULL,
    embedding_model VARCHAR(128) NULL,
    embedding_revision CHAR(40) NULL,
    chunking_revision VARCHAR(32) NOT NULL DEFAULT 'chars800-overlap100-v1',
    UNIQUE KEY uq_chunk (document_id, document_version, chunk_index),
    FOREIGN KEY (document_id) REFERENCES documents(id)
);
CREATE TABLE ingestion_jobs (
    id VARCHAR(36) PRIMARY KEY,
    document_id VARCHAR(64) NOT NULL,
    document_version INT NOT NULL,
    status VARCHAR(16) NOT NULL,
    raw_filename VARCHAR(255) NOT NULL,
    source_filename VARCHAR(255) NOT NULL,
    proposed_title VARCHAR(255) NOT NULL,
    proposed_category VARCHAR(64) NULL,
    proposed_language VARCHAR(16) NOT NULL,
    content_hash CHAR(64) NOT NULL,
    chunks_created INT NOT NULL DEFAULT 0,
    error_code VARCHAR(64) NULL,
    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP NULL,
    INDEX idx_jobs_document (document_id, status),
    FOREIGN KEY (document_id) REFERENCES documents(id)
);
CREATE TABLE products (
    id VARCHAR(32) PRIMARY KEY,
    sku VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(64) NOT NULL,
    brand VARCHAR(64) NOT NULL,
    description TEXT NOT NULL,
    price_gbp DECIMAL(10,2) NOT NULL,
    stock_quantity INT NOT NULL,
    ram_gb INT NULL,
    storage_gb INT NULL,
    warranty_months INT NOT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
CREATE TABLE conversations (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
CREATE TABLE messages (
    id VARCHAR(36) PRIMARY KEY,
    conversation_id VARCHAR(36) NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    source_documents JSON NOT NULL,
    status VARCHAR(32) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_messages_conversation (conversation_id, created_at, id),
    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
);
CREATE TABLE feedback (
    id VARCHAR(36) PRIMARY KEY,
    message_id VARCHAR(36) NOT NULL,
    rating VARCHAR(32) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (message_id) REFERENCES messages(id)
);
CREATE TABLE retrieval_logs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    method VARCHAR(32) NOT NULL,
    query_chars INT NOT NULL,
    hits INT NOT NULL,
    latency_ms DOUBLE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE generation_logs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    model_id VARCHAR(255) NOT NULL,
    status VARCHAR(32) NOT NULL,
    input_tokens INT NULL,
    output_tokens INT NULL,
    latency_ms DOUBLE NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE audit_events (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    action VARCHAR(64) NOT NULL,
    resource_id VARCHAR(96) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE evaluation_runs (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    configuration JSON NOT NULL,
    summary JSON NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE evaluation_results (
    run_id VARCHAR(36) NOT NULL,
    case_id VARCHAR(64) NOT NULL,
    result JSON NOT NULL,
    PRIMARY KEY (run_id, case_id),
    FOREIGN KEY (run_id) REFERENCES evaluation_runs(id)
);
