SELECT DISTINCT ON (s.store_id)
    s.store_name,
    s.location_name,
    p.product_name,
    p.target_quantity,
    p.target_unit,
    sp.actual_product_name,
    sp.package_size,
    sp.advertised_price_usd,
    sp.advertised_price_basis,
    sp.standardized_price_usd,
    sp.price_scope,
    sp.availability_status,
    sp.observation_date,
    sp.source_url,
    sp.price_observation_id
FROM store_products AS sp
JOIN products AS p ON p.product_id = sp.product_id
JOIN stores   AS s ON s.store_id   = sp.store_id
WHERE p.product_name ILIKE '%peanut butter%'
ORDER BY s.store_id, sp.observation_date DESC, sp.price_observation_id DESC;
