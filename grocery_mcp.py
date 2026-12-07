"""MCP server for the Grocery Saver price data in PostgreSQL.

python grocery_mcp.py
"""

import re
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from os import getenv
from urllib.parse import urlsplit

import psycopg
from fastmcp import FastMCP
from psycopg.rows import dict_row

# Multipliers convert quantities to ounces, fluid ounces, or item counts.
UNITS = {
    "oz": ("mass", Decimal(1)),
    "lb": ("mass", Decimal(16)),
    "fl oz": ("volume", Decimal(1)),
    "gallon": ("volume", Decimal(128)),
    "each": ("count", Decimal(1)),
    "count": ("count", Decimal(1)),
}

mcp = FastMCP("grocery-saver")


class PriceBasis(str, Enum):
    """The unit the retailer charges for."""

    package = "package"
    per_lb = "per_lb"
    per_each = "per_each"


def database() -> psycopg.Connection[dict]:
    """Open a PostgreSQL connection using local PG connection settings."""
    return psycopg.connect(
        host=getenv("PGHOST", "127.0.0.1"),
        port=getenv("PGPORT", "5432"),
        dbname=getenv("PGDATABASE", "grocery_saver"),
        connect_timeout=5,
        row_factory=dict_row,
    )


def positive(value: Decimal) -> bool:
    """Check that a price or quantity is finite and positive."""
    return value.is_finite() and value > 0


def standardize_price(
    price: Decimal,
    basis: PriceBasis,
    package_quantity: Decimal | None,
    package_unit: str | None,
    target_quantity: Decimal,
    target_unit: str,
) -> Decimal | None:
    """Price the target quantity when its units are compatible with the quote."""
    if basis == PriceBasis.package:
        quantity, unit = package_quantity, package_unit
    elif basis == PriceBasis.per_lb:
        quantity, unit = Decimal(1), "lb"
    else:
        quantity, unit = Decimal(1), "each"

    quote_unit = UNITS.get(unit)
    comparison_unit = UNITS.get(target_unit)
    if (
        quantity is None
        or quote_unit is None
        or comparison_unit is None
        or quote_unit[0] != comparison_unit[0]
    ):
        return None

    normalized = price * target_quantity * comparison_unit[1]
    normalized /= quantity * quote_unit[1]
    # Keep enough precision for comparison and avoid storing a rounded zero.
    return normalized.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP) or None


def json_record(row: dict) -> dict:
    """Serialize PostgreSQL decimals exactly and dates as ISO strings."""
    record = dict(row)

    for key, value in row.items():
        if isinstance(value, Decimal):
            record[key] = str(value)
        elif isinstance(value, date):
            record[key] = value.isoformat()

    return record


@mcp.tool
def lookup_prices(
    product_name: str,
    variety: str | None = None,
    target_quantity: Decimal | None = None,
    target_unit: str | None = None,
    price_scope: str | None = None,
) -> dict:
    """Find current stored quotes for a grocery name and optional specifications.

    Use product_name for the item (e.g. peanut butter) and variety for a
    descriptor (e.g. creamy). Supply quantity and unit together for a size.
    Optional price_scope selects an exact listing location or online scope.
    """
    name = product_name.strip()
    variant = (variety or "").strip()
    unit = target_unit.strip().lower() if target_unit else None

    if not name:
        return {"status": "invalid_input", "message": "Provide a product name."}
    if (target_quantity is None) != (unit is None) or (
        target_quantity is not None
        and (not positive(target_quantity) or unit not in UNITS)
    ):
        return {
            "status": "invalid_input",
            "message": "Provide a positive target quantity and a supported unit.",
        }

    terms = re.findall(r"[a-z]+", name.lower())
    if {"peanut", "butter"}.issubset(terms):
        missing = []
        if not variant and not {"creamy", "crunchy", "smooth"}.intersection(terms):
            missing.append("variety")
        if target_quantity is None:
            missing.extend(["target_quantity", "target_unit"])
        if missing:
            return {"status": "needs_clarification", "missing_fields": missing}
        name = re.sub(r"\bsmooth\b", "creamy", name, flags=re.IGNORECASE)
        variant = re.sub(r"\bsmooth\b", "creamy", variant, flags=re.IGNORECASE)

    if product_name.strip().lower() == "pasta" and not (variety or "").strip():
        return {
            "status": "needs_clarification",
            "missing_fields": ["variety"],
            "question": "Which pasta shape would you like?",
        }

    comparison_units = []
    comparison_quantities = []
    if target_quantity is not None:
        dimension, factor = UNITS[unit]
        for candidate_unit, (candidate_dimension, candidate_factor) in UNITS.items():
            if candidate_dimension == dimension:
                comparison_units.append(candidate_unit)
                equivalent_quantity = target_quantity * factor / candidate_factor
                comparison_quantities.append(equivalent_quantity)

    with database() as connection:
        products = connection.execute(
            """
            SELECT product_id, product_name, target_quantity, target_unit
            FROM public.products
            WHERE to_tsvector('english', product_name)
                  @@ plainto_tsquery('english', %s)
              AND (%s::boolean OR (target_unit, target_quantity) IN (
                  SELECT * FROM unnest(%s::text[], %s::numeric[])
              ))
            ORDER BY product_name, product_id
            """,
            (
                f"{name} {variant}".strip(),
                target_quantity is None,
                comparison_units,
                comparison_quantities,
            ),
        ).fetchall()
        if not products:
            return {"status": "not_found", "listings": []}
        if len(products) > 1:
            return {
                "status": "needs_clarification",
                "candidates": [json_record(row) for row in products],
            }

        product = products[0]
        listings = connection.execute(
            """
            SELECT latest.*
            FROM (
                SELECT DISTINCT ON (q.store_id, q.price_scope)
                    q.price_observation_id, q.store_id, s.store_name,
                    q.actual_product_name, q.package_size, q.advertised_price_usd,
                    q.advertised_price_basis, q.standardized_price_usd, q.currency,
                    q.observation_date, q.price_scope, q.availability_status,
                    q.source_url, q.normalization_formula, q.comparison_notes
                FROM public.store_products AS q
                JOIN public.stores AS s ON s.store_id = q.store_id
                WHERE q.product_id = %s

                  AND (%s::text IS NULL OR q.price_scope = %s)
                ORDER BY q.store_id, q.price_scope,
                         q.observation_date DESC NULLS LAST,
                         q.price_observation_id DESC
            ) AS latest
                        ORDER BY latest.store_name, latest.price_scope
            """,
            (product["product_id"], price_scope, price_scope),
        ).fetchall()

    unavailable_statuses = {
        "pickup_unavailable_observed",
        "out_of_stock",
        "unavailable",
    }
    comparable = []
    excluded = []

    for row in listings:
        if row["availability_status"] in unavailable_statuses:
            reason = "unavailable"
        elif row["advertised_price_usd"] is None:
            reason = "missing_advertised_price"
        elif row["standardized_price_usd"] is None:
            reason = "missing_standardized_price"
        else:
            comparable.append(row)
            continue

        excluded.append({**json_record(row), "exclusion_reason": reason})

    comparable.sort(key=lambda row: row["standardized_price_usd"])

    status = "no_prices"
    if comparable:
        status = "ok"
    elif excluded:
        status = "no_comparable_prices"

    return {
        "status": status,
        "product": json_record(product),
        "listings": [json_record(row) for row in comparable],
        "excluded_listings": excluded,
    } 


@mcp.tool
def write_price(
    product_id: int,
    store_id: int,
    actual_product_name: str,
    advertised_price_usd: Decimal,
    advertised_price_basis: PriceBasis,
    observation_date: date,
    price_scope: str,
    source_url: str,
    package_quantity: Decimal | None = None,
    package_unit: str | None = None,
) -> dict:
    """Append a confirmed regular retailer quote and return its observation ID.

    Use the retailer's actual listing title and its direct HTTPS product URL.
    Package quotes require a quantity and unit. A weight-based rate can leave
    package size unspecified if the package is variable or unknown. Call this
    after the user confirms the quote.
    """
    listing = actual_product_name.strip()
    scope = price_scope.strip()
    source = source_url.strip()
    unit = package_unit.strip().lower() if package_unit else None
    if not listing or not scope or not positive(advertised_price_usd):
        return {
            "status": "invalid_input",
            "message": "Provide the listing name, price scope, and a positive price.",
        }
    if (
        (package_quantity is None) != (unit is None)
        or (
            package_quantity is not None
            and (not positive(package_quantity) or unit not in UNITS)
        )
        or (advertised_price_basis == PriceBasis.package and package_quantity is None)
    ):
        return {
            "status": "invalid_input",
            "message": "Provide a positive package quantity and a supported unit.",
        }
    try:
        url = urlsplit(source)
        hostname = url.hostname
    except ValueError:
        hostname = None
    if not hostname or url.scheme != "https" or not url.path.strip("/"):
        return {"status": "invalid_input", "message": "Use a direct HTTPS listing URL."}

    package_size = None
    if package_quantity is not None:
        package_size = f"{package_quantity.normalize():f} {unit}"

    with database() as connection:
        product = connection.execute(
            """
            SELECT target_quantity, target_unit
            FROM public.products
            WHERE product_id = %s
            """,
            (product_id,),
        ).fetchone()
        store = connection.execute(
            "SELECT website_url FROM public.stores WHERE store_id = %s",
            (store_id,),
        ).fetchone()
        if not product or not store:
            return {
                "status": "invalid_input",
                "message": "Unknown product or store ID.",
            }

        store_host = (urlsplit(store["website_url"] or "").hostname or "").removeprefix(
            "www."
        )
        if not store_host or not (
            hostname == store_host or hostname.endswith(f".{store_host}")
        ):
            return {
                "status": "invalid_input",
                "message": "Use an official listing URL for the selected retailer.",
            }

        # Serialize concurrent writes for this product/store until commit.
        connection.execute(
            "SELECT pg_advisory_xact_lock(%s::integer, %s::integer)",
            (product_id, store_id),
        )
        existing = connection.execute(
            """
            SELECT price_observation_id
            FROM public.store_products
            WHERE product_id = %s AND store_id = %s AND observation_date = %s
              AND source_url = %s AND advertised_price_usd = %s
              AND advertised_price_basis = %s AND price_scope = %s
              AND package_size IS NOT DISTINCT FROM %s
            LIMIT 1
            """,
            (
                product_id,
                store_id,
                observation_date,
                source,
                advertised_price_usd,
                advertised_price_basis.value,
                scope,
                package_size,
            ),
        ).fetchone()
        if existing:
            return {"status": "duplicate_observation", **existing}

        standardized = standardize_price(
            advertised_price_usd,
            advertised_price_basis,
            package_quantity,
            unit,
            product["target_quantity"],
            product["target_unit"],
        )
        formula = (
            "advertised price × target quantity ÷ priced quantity in common units"
            if standardized is not None
            else None
        )
        inserted = connection.execute(
            """
            INSERT INTO public.store_products (
                product_id, store_id, actual_product_name, package_size,
                advertised_price_usd, advertised_price_basis, standardized_price_usd,
                observation_date, price_scope, source_url, normalization_formula
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING price_observation_id, standardized_price_usd
            """,
            (
                product_id,
                store_id,
                listing,
                package_size,
                advertised_price_usd,
                advertised_price_basis.value,
                standardized,
                observation_date,
                scope,
                source,
                formula,
            ),
        ).fetchone()

    return {
        "status": "saved",
        "has_comparable_price": inserted["standardized_price_usd"] is not None,
        **json_record(inserted),
    }


if __name__ == "__main__":
    if getenv("GROCERY_MCP_TRANSPORT", "http") == "stdio":
        mcp.run(transport="stdio", show_banner=False)
    else:
        mcp.run(transport="http", host="127.0.0.1", port=8888, show_banner=False)


