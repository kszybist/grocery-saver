-- Create the Grocery Saver tables in a fresh PostgreSQL database.
BEGIN;

CREATE TABLE public.products (
    product_id integer PRIMARY KEY,
    product_name text NOT NULL,
    target_quantity numeric NOT NULL CHECK (target_quantity > 0),
    target_unit text NOT NULL
);

CREATE TABLE public.stores (
    store_id integer PRIMARY KEY,
    store_name text NOT NULL,
    location_name text,
    street_address text,
    city text,
    state text,
    store_zip text,
    requested_zip text,
    website_url text,
    fulfillment_context text,
    location_source_url text,
    location_verified_date date,
    location_notes text
);

CREATE TABLE public.store_products (
    product_id integer NOT NULL REFERENCES public.products (product_id),
    store_id integer NOT NULL REFERENCES public.stores (store_id),
    actual_product_name text,
    package_size text,
    advertised_price_usd numeric CHECK (advertised_price_usd > 0),
    advertised_price_basis text,
    retailer_estimated_package_price_usd numeric
        CHECK (retailer_estimated_package_price_usd > 0),
    retailer_maximum_package_price_usd numeric
        CHECK (retailer_maximum_package_price_usd > 0),
    standardized_price_usd numeric CHECK (standardized_price_usd > 0),
    currency text NOT NULL DEFAULT 'USD',
    observation_date date,
    price_scope text,
    availability_status text,
    regular_price_evidence text,
    source_url text,
    normalization_formula text,
    comparison_notes text,
    price_observation_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY
);

COMMIT;
