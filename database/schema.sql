CREATE DATABASE IF NOT EXISTS insightragx;

USE insightragx;

CREATE TABLE IF NOT EXISTS feedback (

    id INT AUTO_INCREMENT PRIMARY KEY,

    question TEXT,

    answer LONGTEXT,

    confidence INT,

    verification VARCHAR(50),

    hallucination VARCHAR(50),

    feedback VARCHAR(50),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
