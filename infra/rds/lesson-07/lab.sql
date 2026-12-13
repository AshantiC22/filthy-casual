-- Run inside psql on the test box (Lesson 7, part D).
\conninfo
SELECT version();

CREATE TABLE products (
  id          serial PRIMARY KEY,
  name        text NOT NULL,
  price_cents integer NOT NULL CHECK (price_cents > 0)   -- money in integer cents, never 0 or negative
);
INSERT INTO products (name, price_cents) VALUES ('Signature Tee', 2600), ('Signature Cutoff', 2400);
SELECT id, name, price_cents / 100.0 AS price_usd FROM products ORDER BY id;

-- The database refuses bad data: this one must fail with a check constraint error.
INSERT INTO products (name, price_cents) VALUES ('Free shirt', 0);
