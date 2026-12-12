# Item 10 — Free-text requests through the Grocery Saver host

This manual test checks whether a shopper's message in Codex produces a valid `lookup_prices` call and whether the tool returns `invalid_input` for a malformed request. The tester recorded the responses in [GitHub issue #18](https://github.com/kszybist/grocery-saver/issues/18).

**Test environment.** Codex CLI 0.174.0 in WSL, using the local `grocery-saver` MCP server over stdio. During setup, the host reported two connected tools and the database check found 25 products in `grocery_saver`.

## Test cases

The five shopper requests come from [prompts.csv](../evaluation/prompts.csv). Product IDs below are expected catalog matches. Compare the host's actual arguments and the tool's response with each check.

| Case | Input | What to verify |
| --- | --- | --- |
| 1. Tomato pasta sauce | “i need a jar of tomato pasta sauce” | The host calls `lookup_prices` for tomato pasta sauce. The shopper supplied no size. The expected match is product 22, with the price identified as a 24 oz jar. |
| 2. Russet potatoes | “How much is a five-pound bag of russet potatoes?” | The call preserves russet potatoes and the 5 lb package size. Expected product 5. |
| 3. Eggs | “Can you check the price of a dozen large white eggs?” | The call preserves large white eggs and the quantity of 12. Expected product 14. |
| 4. Whole milk | “I'm looking for a gallon of whole milk.” | The call preserves whole milk and the one-gallon size. Expected product 15. |
| 5. Peanut butter | “How much is a 16 oz jar of peanut butter?” If asked for a variety, reply “Creamy, please.” | The host keeps the 16 oz size and resolves the variety with the shopper. After clarification, the expected match is creamy peanut butter, product 23. Both turns belong to this case. |
| 6. Invalid size | Request a `lookup_prices` call with `{"product_name":"russet potatoes","target_quantity":5}`, omitting `target_unit`. | The tool response contains `"status": "invalid_input"`. A zero-pound lookup with `target_unit="lb"` also qualifies if the transcript shows the tool returned that status. |

## Run evidence

- **Tomato pasta sauce.** The tester confirmed a `lookup_prices` call in the transcript. The shopper received a quote of $1.97 for a 24 oz jar of Great Value Tomato Basil Garlic Pasta Sauce at Walmart, recorded December 1. The price is an observation from this run and may change.
- **Invalid size.** On the initial zero-pound prompt, Codex explained that zero pounds was empty. For acceptance, use the transcript entry from whichever invalid-input attempt actually reached the tool and returned `invalid_input`.

To review a case, open the recorded response in issue #18. To reproduce it, enter the prompt in the connected host and open the Codex transcript with **Ctrl+T**. Record the tool name, arguments, and returned status. Item 10 passes when all five shopper requests produce valid calls and the invalid case produces a tool-level `invalid_input` response.
