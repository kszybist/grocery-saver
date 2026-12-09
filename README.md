# grocery-saver
# grocery-saver

Grocery Saver is a Model Context Protocol (MCP) server for looking up grocery prices and recording new price observations. It uses PostgreSQL and can run locally as a tool server for Claude Desktop.

## Analysis goal

We evaluate whether answering a clarifying question helps the assistant identify the grocery product the shopper intended. We also check whether the assistant correctly reports that a requested item is missing from the catalog.

## Data sources and collection

The seed dataset contains 25 catalog products and 125 product–store observation rows across five Austin-area retailers: H-E-B, Walmart, Target, Randalls, and Whole Foods Market. The initial observations were compiled from retailer listings with ChatGPT-assisted research and assembled into CSV files for loading into PostgreSQL. Rows include missing or unavailable quotes. Individual listings and their evidence are recorded in [the seed SQL](load_grocery_seed.sql).

| Table | What it records |
| --- | --- |
| [`products`](create_products.sql) | Catalog items, target quantities, and comparison units |
| [`stores`](create_stores.sql) | Retailers, store locations, and fulfillment context |
| [`store_products`](create_store_products.sql) | Actual listing names and sizes, advertised prices and price bases, standardized prices, observation dates, price scopes, availability, source URLs, and comparison notes |

The advertised price is what the retailer displayed. The standardized price estimates the price at the catalog's comparison quantity when the units are compatible. The actual package size remains available for shoppers who want a specific size.

## How the tools work

[`grocery_mcp.py`](grocery_mcp.py) exposes two tools:

- `lookup_prices` uses PostgreSQL full-text search to match catalog products. It can ask for peanut butter variety and size or for pasta shape. It selects the latest observation per store and price scope, then ranks comparable quotes and lists excluded observations separately.
- `write_price` validates and saves a confirmed quote for a catalog product and store. It returns the observation ID and indicates whether the quote can be standardized for comparison.

[`03_peanut_butter_lookup (1).sql`](03_peanut_butter_lookup%20%281%29.sql) is a standalone example that joins products, stores, and price observations to inspect the latest peanut butter quote per store.

### Real quote demonstration

The team saved a verified Target quote for creamy peanut butter and checked its price history in PostgreSQL. The [quote history query](sql/12_quote_history.sql) shows the observation ID, advertised price, observation date, and source URL.

This demonstration is separate from the before-and-after evaluation, which uses a fixed snapshot of the seed data.

## Evaluation methodology

[`prompts.csv`](prompts.csv) contains 29 requests: 11 clear, 10 ambiguous, and 8 with no exact catalog match. [`prompt_scoring.md`](prompt_scoring.md) defines the scripted replies and scoring rules.

1. Record the labels revision, MCP server revision, Claude configuration, and database snapshot. Use the same seed data and configuration throughout the evaluation.
2. Open a fresh conversation per row and send only the text in the `prompt` column. Record the first response and any selected catalog product ID.
3. If the assistant asks a relevant follow-up, provide the corresponding information in `clarification_reply`. Record the final response. Carry the first response forward if there is no follow-up.
4. Score both responses as correct match, correct no-match, wrong match, or unresolved. Score clarification quality and size handling separately using the scoring guide.

Report correct product matches out of the 21 matchable prompts, correct no-match decisions out of the 8 unmatched prompts, and appropriate clarification out of the 10 ambiguous prompts.

## Findings

### Preliminary observations from Claude Desktop

In the manual run of prompts 15–29, Claude used the recorded one-gallon default for whole milk and the one-dozen default for large white eggs. When asked to pick a bag size for frozen blueberries, it selected 16 oz and quoted prices for that package size.

The Gala apples and yellow mustard prompts exposed a gap in how Claude handled shopping-list requests. Claude looked for a list app and did not show a Grocery Saver catalog selection in either response. Some requests without an exact catalog match also triggered follow-up questions or estimates outside the catalog.

These observations cover prompts 15–29. The combined before-and-after scores and chart are pending.

## Limitations and extensions

The seed represents one selected grocery basket and a limited set of retailers and locations. Some observations lack a verified price, a compatible package size, or confirmed availability. Recorded prices can change over time. The prompts were selected for this evaluation, so the results describe these cases.

Future work could record repeated observations across more store locations, capture availability more consistently, and evaluate a larger set of shopper requests.

## Reproduce the setup

Clone the repository and install its Python dependencies:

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

The seed script reports the loaded counts. A fresh database should contain 25 products, 5 stores, and 125 observation rows.

Use [`.env.example`](.env.example) to identify the connection settings. Set the PostgreSQL host, database, username, password, and SSL settings in your environment or Claude configuration. Supply credentials privately.

### Claude Desktop on macOS

Add a server entry to `~/Library/Application Support/Claude/claude_desktop_config.json` under `mcpServers`. Replace the paths and connection placeholders with your local values, then restart Claude Desktop.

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

Confirm that both tools are available. A request for “pasta” should prompt for the pasta shape.

### Run the potato lookup test

With the virtual environment active, set the PostgreSQL connection variables using `.env.example` as a reference. Point them at a test database loaded with `load_grocery_seed.sql`, then run:

```bash
python -m pytest tests/test_potato_lookup.py -q
```

This read-only test checks that the unavailable Target quote for 5 lb of russet potatoes is excluded and that H-E-B ranks first among the comparable seed prices.
