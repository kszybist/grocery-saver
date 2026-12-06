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
)
