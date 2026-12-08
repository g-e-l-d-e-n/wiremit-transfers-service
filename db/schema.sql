DROP TABLE IF EXISTS transfers, recipients, customers CASCADE;

CREATE TABLE customers (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE recipients (
    id             SERIAL PRIMARY KEY,
    customer_id    INTEGER      NOT NULL REFERENCES customers(id),
    name           VARCHAR(100) NOT NULL,
    account_number VARCHAR(50)  NOT NULL,
    UNIQUE (id, customer_id)
);

CREATE TABLE transfers (
    id           SERIAL PRIMARY KEY,
    customer_id  INTEGER       NOT NULL REFERENCES customers(id),
    recipient_id INTEGER       NOT NULL,
    amount       NUMERIC(10,2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee          NUMERIC(10,2) NOT NULL CHECK (fee >= 2),
    total        NUMERIC(10,2) NOT NULL,
    status       VARCHAR(10)   NOT NULL DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED')),
    created_at   TIMESTAMPTZ   NOT NULL DEFAULT now(),
    CHECK (total = amount + fee),
    FOREIGN KEY (recipient_id, customer_id)
        REFERENCES recipients (id, customer_id)
);