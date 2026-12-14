-- NIDO: migración 002
-- Persistencia de tokens JWT revocados.

CREATE TABLE IF NOT EXISTS revoked_tokens (
    jti VARCHAR(255) NOT NULL,
    expires_at DATETIME NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (jti),
    INDEX idx_revoked_tokens_expires (expires_at)
) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;