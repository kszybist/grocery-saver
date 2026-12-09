# Grocery Saver

Grocery Saver is a Model Context Protocol (MCP) server for looking up grocery prices and recording new price observations. It uses PostgreSQL and can run locally as a tool server for Claude Desktop.

## Analysis goal

We evaluate whether answering a clarifying question helps the assistant identify the grocery product the shopper intended. We also check whether the assistant correctly reports that a requested item is missing from the catalog.

## Data sources and collection

The seed dataset contains 25 catalog products and 125 product–store observation rows across five retailers: H-E-B, Walmart, Target, Randalls, and Whole Foods Market. The initial observations were compiled from retailer listings with ChatGPT-assisted research and assembled into CSV files for loading into PostgreSQL. Some rows record missing or unavailable quotes. Individual listings and their sources are recorded in the [seed SQL](load_grocery_seed.sql).

| Table | What it records |
| --- | --- |
| [`products`](create_products.sql) | Catalog items, target quantities, and comparison units |
| [`stores`](create_stores.sql) | Retailers, store locations, and fulfillment context |
| [`store_products`](create_store_products.sql) | Listing names and sizes, advertised and standardized prices, observation dates, availability, source URLs, and comparison notes |

The advertised price is what the retailer displayed. The standardized price estimates the price at the catalog's comparison quantity when units are compatible. The actual package size remains available for shoppers who want a specific size.

## How the tools work

[`grocery_mcp.py`](grocery_mcp.py) exposes two tools:

- `lookup_prices` uses PostgreSQL full-text search to match catalog products. It can ask for details such as peanut butter variety or pasta shape. It selects the latest observation per store and price scope, ranks comparable quotes, and lists excluded observations separately.
- `write_price` validates and saves a confirmed quote for a catalog product and store. It returns the observation ID and indicates whether the quote can be standardized for comparison.

The [peanut butter lookup query](03_peanut_butter_lookup%20%281%29.sql) shows how to join products, stores, and price observations to inspect the latest peanut butter quote per store.

### Real quote demonstration

The team saved a Target quote for creamy peanut butter and checked its price history in PostgreSQL. See the [demo screenshots](docs/demo/) and the [quote history query](sql/12_quote_history.sql), which shows the observation ID, advertised price, observation date, and source URL.

## Testing and validation

- The [automated potato lookup test](tests/test_potato_lookup.py) checks that the unavailable Target quote for 5 lb of russet potatoes is excluded and that H-E-B ranks first among comparable seed prices. See [how to run the test](#run-the-potato-lookup-test).
- The [manual host validation notes](item-10-host-validation.md) document free-text tool-call checks in Codex CLI.

## Evaluation methodology

[`prompts.csv`](prompts.csv) contains 29 requests: 11 clear, 10 ambiguous, and 8 with no exact catalog match. [`prompt_scoring.md`](prompt_scoring.md) defines the scripted replies and scoring rules.

1. Record the prompt revision, MCP server revision, Claude configuration, and database snapshot. Keep the catalog and price observations fixed throughout the evaluation.
2. Open a fresh conversation for each prompt. Send the prompt exactly as written and record the first response and any selected catalog product ID.
3. If Claude asks a relevant follow-up, provide the corresponding scripted clarification and record the final response. Carry the first response forward for scoring when there is no follow-up.
4. Score each response as a correct match, correct no-match, wrong match, or unresolved. Score clarification quality and size handling using the scoring guide.

The evaluation tracks correct product matches out of 21 matchable prompts, correct no-match decisions out of 8 unmatched prompts, and appropriate clarification out of 10 ambiguous prompts.

## Findings

### Preliminary observations from Claude Desktop

In the manual run of prompts 15–29, Claude used the recorded one-gallon default for whole milk and the one-dozen default for large white eggs. When asked to pick a bag size for frozen blueberries, it selected 16 oz and quoted prices for that package size.

The Gala apples and yellow mustard prompts exposed a gap in how Claude handled shopping-list requests. It looked for a list app and did not show a Grocery Saver catalog selection in either response. Some requests without an exact catalog match also triggered follow-up questions or estimates outside the catalog.

The combined before-and-after scores and chart for all 29 prompts are pending.

## Limitations and extensions

The seed represents a selected grocery basket and a limited set of retailers and locations. Some observations lack a verified price, a compatible package size, or confirmed availability. Prices can change after the observation date. The evaluation describes performance on the selected prompts.

Future work could collect repeated observations across more store locations, record availability more consistently, and evaluate a larger set of shopper requests.

## Reproduce the setup

Clone the repository and install the Python dependencies:

```bash
git clone https://github.com/kszybist/grocery-saver.git
cd grocery-saver
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

In a fresh PostgreSQL database, run these files in order. In Cloud SQL Studio, select the target database and run each file in a SQL editor tab.

1. `create_products.sql`
2. `create_stores.sql`
3. `create_store_products.sql`
4. `load_grocery_seed.sql`

The expected seed counts are 25 products, 5 stores, and 125 observation rows. Use [`.env.example`](.env.example) as a reference for the PostgreSQL connection settings. Store credentials locally.

### Claude Desktop on macOS

Add the `grocery-saver` entry under `mcpServers` in `~/Library/Application Support/Claude/claude_desktop_config.json`. Replace the example paths and database settings with your own values, then restart Claude Desktop.

```json
{
  "mcpServers": {
    "grocery-saver": {
      "command": "/absolute/path/to/grocery-saver/.venv/bin/python",
      "args": ["/absolute/path/to/grocery-saver/grocery_mcp.py"],
      "env": {
        "PGHOST": "YOUR_DATABASE_HOST",
        "PGPORT": "5432",
        "PGDATABASE": "grocery_saver",
        "PGUSER": "YOUR_DATABASE_USERNAME",
        "PGPASSWORD": "YOUR_DATABASE_PASSWORD",
        "PGSSLMODE": "require",
        "GROCERY_MCP_TRANSPORT": "stdio"
      }
    }
  }
}
```

Confirm the connection by asking Grocery Saver to look up a gallon of whole milk. Check that Claude calls `lookup_prices` and returns recorded listings.

### Run the potato lookup test

With the virtual environment active, set the PostgreSQL connection variables using `.env.example` as a reference. Point them at a test database prepared with the four SQL files above, then run:

```bash
python -m pytest tests/test_potato_lookup.py -q
```

This read-only test checks that the unavailable Target quote is excluded and that H-E-B ranks first among the comparable seed prices.
