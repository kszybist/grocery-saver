# Grocery Saver

Grocery Saver is a Model Context Protocol (MCP) server used to look up prices of particular grocery items and identify the lowest cost options across multiple stores. It uses PostgreSQL and can run locally in Claude Desktop or Codex.

## Analysis goal

The goal of this project is to demonstrate the feasibility of using MCP to allow AI applications to more quickly identify low cost grocery items by querying an existing database. We evaluate whether answering a clarifying question helps the assistant identify the grocery product the shopper intended. We also check whether the assistant correctly reports when the catalog has no exact match.

## Data sources and collection

The seed dataset contains 25 catalog products and 125 product–store observations across five retailers: H-E-B, Walmart, Target, Randalls, and Whole Foods Market. We compiled the initial observations from retailer listings with ChatGPT-assisted research and assembled them into CSV files for loading into PostgreSQL. Some rows record missing or unavailable quotes. The [seed SQL](load_grocery_seed.sql) includes the individual listings and their source URLs.

| Table | What it records |
| --- | --- |
| [`products`](create_products.sql) | Catalog items, target quantities, and comparison units |
| [`stores`](create_stores.sql) | Retailers, store locations, and fulfillment context |
| [`store_products`](create_store_products.sql) | Listing names, package sizes, advertised prices and price bases, standardized prices, observation dates, price scopes, availability, source URLs, and comparison notes |

The advertised price is what the retailer displayed. The standardized price estimates the price at the catalog's comparison quantity when the units are compatible. We retain the actual package size for shoppers looking for a specific size.

## How the tools work

[`grocery_mcp.py`](grocery_mcp.py) exposes two tools.

- `lookup_prices` uses PostgreSQL full-text search to match catalog products. It can ask for details such as peanut butter variety or pasta shape. It selects the latest observation per store and price scope, ranks comparable quotes, and reports excluded observations separately.
- `write_price` validates and saves a confirmed quote for a catalog product and store. It returns the observation ID and indicates whether the quote can be standardized for comparison.

The [peanut butter lookup query](03_peanut_butter_lookup%20%281%29.sql) shows how to join products, stores, and price observations to inspect the latest peanut butter quote per store.

### Real quote demonstration

The team saved a Target quote for creamy peanut butter and checked its price history in PostgreSQL. The [demo screenshots](docs/demo/) document the demonstration. The [quote history query](sql/12_quote_history.sql) shows the observation ID, advertised price, observation date, and source URL.

## Testing and validation

- The [automated potato lookup test](tests/test_potato_lookup.py) checks that the unavailable Target quote for 5 lb of russet potatoes is excluded and that H-E-B ranks first among comparable seed prices. See [how to run the test](#run-the-potato-lookup-test).
- The [manual host validation notes](item-10-host-validation.md) document free-text tool-call checks in Codex CLI. The prompt evaluation below was conducted in Claude Desktop.

## Evaluation methodology

We evaluated 29 shopper requests from [`prompts.csv`](prompts.csv). The set includes 11 clear requests, 10 ambiguous requests, and 8 requests with no exact catalog match. [`prompt_scoring.md`](prompt_scoring.md) defines the scripted replies and scoring rules.

1. Start a fresh conversation for each prompt and record the first response and any selected catalog product ID.
2. If Claude asks a relevant follow-up, provide the corresponding scripted reply and record the final response. Carry forward the first score when there is no follow-up.
3. Score each response as a correct match, correct no-match, wrong match, or unresolved. Score clarification quality and size handling separately.

A **correct match** means the assistant selected the expected catalog product ID. A **correct no-match** means it explicitly reported that there was no exact catalog match for an unmatched prompt. A **wrong match** means it selected an incorrect product ID. An **unresolved** response includes cases where the assistant did not make a selection or correctly report a catalog miss.

The [evaluation responses](evaluation/results.csv) record what happened for each prompt, including deviations from the scripted interaction. The [run notes](evaluation/evaluation/run_info.md) record the project revision and database snapshot. That snapshot included the 125 seed observations and one saved Target quote.

## Findings

![Grouped bar chart comparing first and final scored responses across four Grocery Saver outcomes](figures/results.png)

| Outcome | First response | Final scored response |
| --- | ---: | ---: |
| Correct match | 11 of 21 matchable prompts | 17 of 21 matchable prompts |
| Correct no-match | 7 of 8 unmatched prompts | 7 of 8 unmatched prompts |
| Wrong match | 1 of 29 prompts | 1 of 29 prompts |
| Unresolved | 10 of 29 prompts | 4 of 29 prompts |

Six prompts moved from unresolved to a correct match. Separately, **4 of 10 ambiguous prompts** met the clarification criteria. A response could select the correct product and still miss the expected follow-up question.

Claude used the expected default sizes for whole milk and large white eggs. It chose a 16 oz bag when asked to pick a size for frozen blueberries. For the Gala apples and yellow mustard prompts, it looked for a shopping-list app and showed no Grocery Saver catalog selection.

### Reproduce the evaluation results

From the repository root, run these commands in order after installing the dependencies below. They use the committed [evaluation responses](evaluation/results.csv) to regenerate the [scored results](evaluation/results_scored.csv), [summary](evaluation/summary.csv), and chart.

**macOS or Linux**

```bash
./.venv/bin/python evaluation/score_results.py
./.venv/bin/python evaluation/plot_results.py
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe evaluation/score_results.py
.\.venv\Scripts\python.exe evaluation/plot_results.py
```

These commands reproduce the analysis of the recorded responses. Running the prompts again in Claude Desktop is a new evaluation and may yield different responses.

## Limitations and extensions

The seed covers a selected grocery basket and a limited set of retailers and locations. Some observations lack a verified price, a compatible package size, or confirmed availability. Prices can change after the observation date.

The evaluation used 29 hand-picked prompts with one recorded run per prompt. The results describe those cases. They do not establish how often the same outcomes would occur across repeated runs or other grocery requests.

Future work could collect repeated observations across more store locations, record availability more consistently, and test a wider range of shopper requests across multiple runs.

## Reproduce the setup

Install Git and Python 3.13. Choose [Codex](#add-grocery-saver-to-codex) or [Claude Desktop](https://claude.com/download) as your MCP host. We used Python 3.13 for the macOS setup. See the [Claude Desktop system requirements](https://support.claude.com/en/articles/10065433-install-claude-desktop) for supported operating systems. The Linux app is in beta.

### Install Grocery Saver

**macOS, Linux, or WSL terminal**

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
- **Fresh database.** Create a PostgreSQL database and run these SQL files in order: [`create_products.sql`](create_products.sql), [`create_stores.sql`](create_stores.sql), [`create_store_products.sql`](create_store_products.sql), and [`load_grocery_seed.sql`](load_grocery_seed.sql). The expected seed counts are 25 products, 5 stores, and 125 observation rows.

Use [`.env.example`](.env.example) as a reference for the connection variables. Keep working credentials out of GitHub.

### Add Grocery Saver to Claude Desktop

Open **Settings → Desktop app → Extensions → Local MCP servers → Edit config**. If your version shows a **Developer** settings page, look for **Edit Config** there. You can also open the config file directly.

| Operating system | Claude config file | Python executable inside the repository |
| --- | --- | --- |
| macOS | `~/Library/Application Support/Claude/claude_desktop_config.json` | `.venv/bin/python` |
| Windows | `%APPDATA%\Claude\claude_desktop_config.json` | `.venv\Scripts\python.exe` |
| Linux | `~/.config/Claude/claude_desktop_config.json` | `.venv/bin/python` |

If your config is empty, use the full example below. If it already contains settings, keep them and add `mcpServers` as a top-level property if it is missing. Add `grocery-saver` inside `mcpServers`. Replace `command` and `args` with absolute paths on your computer and fill in the PostgreSQL settings.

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

Change the port, database name, or SSL mode if your connection uses different settings.

On Windows, use JSON-escaped backslashes. Replace the `command` and `args` lines with paths like these:

```json
"command": "C:\\Users\\YourName\\grocery-saver\\.venv\\Scripts\\python.exe",
"args": ["C:\\Users\\YourName\\grocery-saver\\grocery_mcp.py"],
```

### Verify the connection

1. Save the config, fully quit Claude Desktop, and reopen it.
2. Open a new chat and check **+ → Connectors** for **grocery-saver**.
3. Ask “Use Grocery Saver to look up a gallon of whole milk.”
4. Confirm that Claude calls `lookup_prices` and returns recorded listings.

If Grocery Saver is missing, check the JSON syntax and both file paths. If it appears but the lookup fails, check that your computer can reach PostgreSQL and that the database settings are correct.

### Add Grocery Saver to Codex

The Codex CLI and the Codex extension for VS Code share one MCP configuration when both run under the same WSL user. Complete the Linux installation steps and PostgreSQL setup above in WSL. If you use a database proxy, keep it running at a host and port reachable from WSL.

#### Register the server once

From the repository root in WSL, run `pwd` to get the absolute path to your clone. Add the following tables to `~/.codex/config.toml` in your WSL home directory (create the directory and file if needed). If an entry for `grocery-saver` already exists, edit it in place. Replace both occurrences of `/absolute/path/to/grocery-saver` with the path from `pwd`, then fill in your PostgreSQL settings. Keep this user-level file private since it contains your database password.

```toml
[mcp_servers.grocery-saver]
command = "/absolute/path/to/grocery-saver/.venv/bin/python"
args = ["/absolute/path/to/grocery-saver/grocery_mcp.py"]

[mcp_servers.grocery-saver.env]
GROCERY_MCP_TRANSPORT = "stdio"
PGHOST = "YOUR_DATABASE_HOST"
PGPORT = "5432"
PGDATABASE = "grocery_saver"
PGUSER = "YOUR_DATABASE_USERNAME"
PGPASSWORD = "YOUR_DATABASE_PASSWORD"
PGSSLMODE = "require"
```

Codex starts the Python server when it connects. Use the port, database name, and SSL mode for your connection. See the [Codex MCP configuration reference](https://developers.openai.com/codex/mcp/).

#### Open a Codex chat

- **WSL terminal.** Install the [Codex CLI](https://developers.openai.com/codex/cli/) in WSL. Run `codex mcp list` and confirm that `grocery-saver` appears. From the repository root, run `codex`, sign in if prompted, and type `/mcp` in the chat to check that the server is connected.
- **VS Code.** Install Microsoft's WSL extension and run `code .` from the repository root in WSL. Check that the lower-left corner shows your WSL distribution. In that window, install or enable the [Codex extension](https://developers.openai.com/codex/ide/), open **Codex** in the sidebar, sign in, and start a new local chat. If Codex was already open when you edited the configuration, reload the window first.

#### Make a test lookup

Paste this request into either chat.

> Use Grocery Saver's `lookup_prices` tool to look up 5 lb of russet potatoes. Show me the cheapest comparable store and any excluded quotes.

Open the tool call in the conversation and check that Codex invoked `lookup_prices`. With the original seed data, H-E-B ranks first and Target is excluded because its quote is unavailable. A database with newer observations may return a different ranking.

To test clarification, ask “Call `lookup_prices` with `product_name` set to `pasta` and leave the shape unspecified.” The tool should ask which pasta shape you want. Reply with a shape and check that Codex calls the tool again with your answer.

If the server fails to start, check that both absolute paths exist in WSL and that the virtual environment has the dependencies from `requirements.txt`. If the tool runs but reports a database connection error, check the PostgreSQL settings and proxy connection, if applicable.

### Run the potato lookup test

From the repository root, set the PostgreSQL connection variables in your terminal using `.env.example` as a reference. Use a test database prepared with the four SQL files above. Claude Desktop's connection settings are passed to its tool process, so set them separately in the terminal for this test.

**macOS or Linux**

```bash
./.venv/bin/python -m pytest tests/test_potato_lookup.py -q
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_potato_lookup.py -q
```

This read-only test checks that the unavailable Target quote for 5 lb of russet potatoes is excluded and that H-E-B ranks first among comparable seed prices.
