CREATE TABLE public.products (
    product_id integer PRIMARY KEY,
    product_name text NOT NULL,
    target_quantity numeric NOT NULL CHECK (target_quantity > 0),
    target_unit text NOT NULL
)
