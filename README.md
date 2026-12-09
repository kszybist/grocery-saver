# Grocery Saver

Grocery Saver is a Model Context Protocol (MCP) server for looking up grocery prices and recording new price observations. It uses PostgreSQL and can run locally as a tool server for Claude Desktop.

## Analysis goal

We evaluate whether answering a clarifying question helps the assistant identify the grocery product the shopper intended. We also check whether the assistant correctly reports that a requested item is missing from the catalog.

## Data sources and collection

The seed dataset contains 25 catalog products and 125 product–store observation rows across five retailers: H-E-B, Walmart, Target, Randalls, and Whole Foods Market. The initial observations were compiled from retailer listings with ChatGPT-assisted research and assembled into CSV files for loading into PostgreSQL. Some rows record missing or unavailable quotes. Individual listings and their sources are recorded in the [seed SQL](https://github.com/kszybist/grocery-saver/blob/main/load_grocery_seed.sql).

| Table | What it records |
| --- | --- |
| [`products`](https://github.com/kszybist/grocery-saver/blob/main/create_products.sql) | Catalog items, target quantities, and comparison units |
| [`stores`](https://github.com/kszybist/grocery-saver/blob/main/create_stores.sql) | Retailers, store locations, and fulfillment context |
| [`store_products`](https://github.com/kszybist/grocery-saver/blob/main/create_store_products.sql) | Listing names and sizes, advertised and standardized prices, observation dates, availability, source URLs, and comparison notes |

The advertised price is what the retailer displayed. The standardized price estimates the price at the catalog's comparison quantity when units are compatible. The actual package size remains available for shoppers who want a specific size.

## How the tools work

[`grocery_mcp.py`](https://github.com/kszybist/grocery-saver/blob/main/grocery_mcp.py) exposes two tools:

- `lookup_prices` uses PostgreSQL full-text search to match catalog products. It can ask for details such as peanut butter variety or pasta shape. It selects the latest observation per store and price scope, ranks comparable quotes, and lists excluded observations separately.
- `write_price` validates and saves a confirmed quote for a catalog product and store. It returns the observation ID and indicates whether the quote can be standardized for comparison.

The [peanut butter lookup query](https://github.com/kszybist/grocery-saver/blob/main/03_peanut_butter_lookup%20%281%29.sql) shows how to join products, stores, and price observations to inspect the latest peanut butter quote per store.

### Real quote demonstration

The team saved a Target quote for creamy peanut butter and checked its price history in PostgreSQL. See the [demo screenshots](https://github.com/kszybist/grocery-saver/tree/main/docs/demo) and the [quote history query](https://github.com/kszybist/grocery-saver/blob/main/sql/12_quote_history.sql), which shows the observation ID, advertised price, observation date, and source URL.

## Testing and validation

- The [automated potato lookup test](https://github.com/kszybist/grocery-saver/blob/main/tests/test_potato_lookup.py) checks that the unavailable Target quote for 5 lb of russet potatoes is excluded and that H-E-B ranks first among comparable seed prices. See [how to run the test](#run-the-potato-lookup-test).
- The [manual host validation notes](https://github.com/kszybist/grocery-saver/blob/main/item-10-host-validation.md) document free-text tool-call checks in Codex CLI.

## Evaluation methodology

[`prompts.csv`](https://github.com/kszybist/grocery-saver/blob/main/prompts.csv) contains 29 requests: 11 clear, 10 ambiguous, and 8 with no exact catalog match. [`prompt_scoring.md`](https://github.com/kszybist/grocery-saver/blob/main/prompt_scoring.md) defines the scripted replies and scoring rules.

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

Install Git, Python 3.13, and [Claude Desktop](https://claude.com/download). Python 3.13 was used in our macOS setup. See the [Claude Desktop system requirements](https://support.claude.com/en/articles/10065433-install-claude-desktop) for supported versions of macOS, Windows, and Linux. The Linux app is in beta.

### Install Grocery Saver

**macOS or Linux terminal**

```bash
git clone https://github.com/kszybist/grocery-saver.git
cd grocery-saver
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
git clone https://github.com/kszybist/grocery-saver.git
cd grocery-saver
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Connect to PostgreSQL

- **Shared team database.** Use the host, port, database name, username, password, and SSL mode provided by the team for your authorized connection.
- **Fresh database.** Create a PostgreSQL database and run `create_products.sql`, `create_stores.sql`, `create_store_products.sql`, and `load_grocery_seed.sql` in that order. The expected seed counts are 25 products, 5 stores, and 125 observation rows.

Use [`.env.example`](https://github.com/kszybist/grocery-saver/blob/main/.env.example) as a reference for the connection variables. Keep actual credentials out of GitHub.

### Add Grocery Saver to Claude Desktop

In Claude Desktop, open **Settings → Desktop app → Extensions → Local MCP servers → Edit config**. If your version shows a **Developer** settings page, look for **Edit Config** there. You can also open the config file directly.

| Operating system | Claude config file | Python executable inside the repository |
| --- | --- | --- |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` | `.venv/bin/python` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` | `.venv\Scripts\python.exe` |
| Linux | `~/.config/Claude/claude_desktop_config.json` | `.venv/bin/python` |

If your config is empty, use the full example below. If it already contains settings, keep them and add `mcpServers` as a top-level property if it’s missing. Add the `grocery-saver` entry inside `mcpServers`. Then replace `command` and `args` with absolute paths on your computer and fill in the PostgreSQL settings.

```json
{
  "mcpServers": {
    "grocery-saver": {
      "command": "/absolute/path/to/grocery-saver/.venv/bin/python",
      "args": ["/absolute/path/to/grocery-saver/grocery_mcp.py"],
      "env": {
        "GROCERY_MCP_TRANSPORT": "stdio",
        "PGHOST": "YOUR_DATABASE_HOST",
        "PGPORT": "5432",
        "PGDATABASE": "grocery_saver",
        "PGUSER": "YOUR_DATABASE_USERNAME",
        "PGPASSWORD": "YOUR_DATABASE_PASSWORD",
        "PGSSLMODE": "require"
      }
    }
  }
}
```

The example uses port `5432`, database `grocery_saver`, and SSL mode `require`. Change those values if your PostgreSQL connection uses different settings.

On Windows, use JSON-escaped backslashes in your paths. Replace the two corresponding lines in the example with paths like these:

```json
"command": "C:\\Users\\YourName\\grocery-saver\\.venv\\Scripts\\python.exe",
"args": ["C:\\Users\\YourName\\grocery-saver\\grocery_mcp.py"],
```

### Verify the connection

1. Save the config, fully quit Claude Desktop, and reopen it.
2. Open a new chat and check **+ → Connectors** for **grocery-saver**.
3. Ask “Use Grocery Saver to look up a gallon of whole milk.”
4. Confirm that Claude calls `lookup_prices` and returns recorded listings.

If Grocery Saver is missing from the menu, check the config syntax and the two file paths. If it appears but the lookup fails, check that your computer can reach the database and that the PostgreSQL settings are correct.

This setup runs Grocery Saver locally through Claude Desktop. Browser and mobile access would require a separately deployed remote MCP server.

### Run the potato lookup test

From the repository folder, set the PostgreSQL connection variables in your terminal using `.env.example` as a reference. Use a test database prepared with the four SQL files above. Settings entered in Claude Desktop’s config apply to Claude’s tool process, so set them separately in the terminal for this test.

**macOS or Linux**

```bash
./.venv/bin/python -m pytest tests/test_potato_lookup.py -q
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_potato_lookup.py -q
```

This read-only test checks that the unavailable Target quote for 5 lb of russet potatoes is excluded and that H-E-B ranks first among comparable seed prices.
