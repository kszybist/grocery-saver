import asyncio
from decimal import Decimal

from fastmcp import Client

from grocery_mcp import mcp


def test_russet_potatoes_exclude_unavailable_target_quote():
    async def call_lookup():
        async with Client(mcp) as client:
            return await client.call_tool(
                "lookup_prices",
                {
                    "product_name": "russet potatoes",
                    "target_quantity": 5,
                    "target_unit": "lb",
                },
            )

    data = asyncio.run(call_lookup()).data

    assert data["status"] == "ok"
    assert data["listings"][0]["store_name"] == "H-E-B"
    assert Decimal(str(data["listings"][0]["standardized_price_usd"])) == Decimal(
        "2.97"
    )
    assert all(row["store_name"] != "Target" for row in data["listings"])
    assert any(
        row["store_name"] == "Target" and row["exclusion_reason"] == "unavailable"
        for row in data["excluded_listings"]
    )
