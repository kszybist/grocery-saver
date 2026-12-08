SELECT price_observation_id, advertised_price_usd, observation_date, source_url
FROM store_products
WHERE product_id = 23 AND store_id = 3
ORDER BY observation_date;
