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
)
