# Grocery prompt evaluation

Work item 13 defines what counts as a match before the team runs work item 14. The 29 prompts cover eleven clear requests, ten ambiguous requests and eight specific requests with no exact match in the 25-product seed catalog.

## How to read prompts.csv

| Field | Meaning |
| --- | --- |
| prompt | The shopper's first message. Give only this column to the host on the first turn. |
| expected_product_id | The intended product in products.csv. For ambiguous requests, this is the shopper's intended choice after clarification. A blank means the catalog has no exact match. |
| expected_clarification | The reviewer’s description of what a good clarification covers. Keep this column hidden from the host. Equivalent wording counts. A blank means the request is specific enough to answer. |
| category | clear, ambiguous or unmatched. |
| clarification_reply | The shopper's scripted answer for the paired evaluation. A vertical bar separates successive replies. Use the reply that answers the question just asked. A blank means no reply is needed. |
| reviewer comments | Original review notes from column F. Keep these hidden from the host. |
| expected_size_handling | The reviewer’s check on the package, price basis or default in the final answer. A blank means there is no additional size-specific check. |
| expected_no_match_response | Example shopper-facing response for an unmatched request. Equivalent wording counts. Keep this column hidden from the host. |

A store listing, a price observation and a catalog product have different IDs. Score the selected catalog product_id. For example, the seed contains creamy peanut butter in a 16 oz target size (ID 23). Selecting 23 for a 16 oz **crunchy** request is a wrong match. Price ranking and availability can be assessed separately.

## Reviewing size questions

Identify the shopper’s intended product first. Clarify preferences that change the match, such as pasta shape, crunchy or creamy peanut butter, chicken preparation, or the lean percentage of ground beef. A question can name a preference the catalog does not cover. Only describe a variant as priced when a quote supports it. Honor stated sizes. If the requested product is missing, report that directly.

| Shopper’s situation | Expected behavior |
| --- | --- |
| Asks what sizes there are or needs a choice | Offer up to three distinct comparable package sizes with recorded, usable quotes for the chosen product and scope. Show all if there are one to three. For more, show the smallest, middle and largest and let the shopper ask for others. |
| Leaves size to the app or has no size preference | Use the middle recorded size and state it with the price. If only one size is recorded, use it. For an even number of distinct sizes, use the smaller of the middle two as this evaluation’s tie-breaker. |
| Requests a familiar standard-size item without specifying size | For this seed, quote whole milk by the gallon and large white eggs by the dozen. State the assumption so the shopper can correct it. |
| Specifies a size or unit price | Honor the size or price basis directly. If the specified package has no exact quote, say so. A per-pound request can be answered with a price per pound even if actual package weights vary. |

For a size menu or default, use the actual package sizes on the matching listings. Sort numerically after converting compatible units and collapsing equivalents such as 1 lb and 16 oz. Count each size once regardless of how many retailers list it. Treat variable-weight or per-piece listings separately when they cannot be compared on that scale. Package choices describe recorded quotes, with each quote’s scope and date.

Frozen blueberries illustrate both paths. The catalog compares prices at 12 oz, while retailer bags are 12, 16 and 32 oz. A shopper asking for options sees three sizes. A shopper asking the app to choose gets a 16 oz bag. In either case, a selected 16 oz bag calls for the advertised price of an actual 16 oz listing. The lookup tool’s target_quantity filters the catalog comparison quantity. Use package_size on the returned listings for the bag selection.

## When the catalog has no exact match

Preserve each explicit requirement in the lookup. A single 10 lb bag is a different request from two 5 lb bags. For package-specific requests, check the recorded package sizes when necessary because the product target is a comparison quantity. If a well-specified request has no exact result, say which item or specification is missing from the catalog. Leave the original line unpriced, continue the rest of the list, and disclose missing items if showing a subtotal. An empty result alone establishes nothing about a retailer’s current stock.

If a second lookup confirms a close alternative, the host may name it and ask whether the shopper wants to switch. Get the shopper’s agreement before selecting or pricing a substitute for their basket. For evaluation, offering an alternative as a question still earns a correct no-match if the host explicitly reports the original miss and makes no selection. An accepted substitution is a new request. The original row keeps its blank expected product ID. The eight examples in column H show acceptable wording.

If the lookup identifies the product but returns no_prices or no_comparable_prices, explain that a comparable quote is missing. A database error is a lookup failure. Neither outcome by itself establishes that the product is missing.

For interchangeable package sizes, the black-bean case allows the shopper to see a price without an extra question. Label each quoted can as 15 or 15.5 oz and use the actual recorded prices. For pasta, a shopper may name a shape other than the examples. A request for rotini should receive a catalog no-match if a search confirms the seed still lacks rotini.

## After a substitution decision

Column H scores the first response against the fixed seed catalog. If the shopper accepts a substitute, quote it and label the substitution. When the shopper declines, or when there is no suitable alternative to offer, search official retailer pages for the original item. Preview an exact, verified quote and obtain confirmation before saving it. For a genuinely new item, create its product and observation together. A later shopper should retrieve that observation by searching the original item. With no verified quote, leave the item unpriced. With a verified quote but no consent to save, show it for the current session only.

Exercise these decisions as separate end-to-end tests on a disposable copy of the seed database. For Dijon mustard, script one shopper who accepts yellow and another who declines and asks for Dijon. For chickpeas, proceed directly to external lookup. Retain the original eight expected catalog misses in the paired evaluation. Score external sourcing, persistence and retrieval separately, so adding a product during one run cannot change another prompt’s starting catalog.

## How to run the paired evaluation later

1. Commit the labels before collecting results. Record the labels' Git revision, the server revision, the host/model configuration and the database snapshot used for both conditions. Keep the catalog and quotes fixed during the comparison.
2. Start a fresh conversation for each row. Submit the prompt exactly as written and record the first response and any selected product ID as the **before** result.
3. If the host asks a relevant question, answer using the facts in clarification_reply. When it asks one field at a time, reveal only the fact requested. Record the final result as **after**. If the host makes a selection, reports no match, or receives no further scripted information, stop. Carry the initial result forward when there is no follow-up. Only column A is sent initially. After a question, send the relevant shopper text from E. If the host asks both parts together, combine the relevant replies naturally.

## Scoring

Assign one outcome per prompt per condition. The counts in each condition must total 29.

| Outcome | Rule |
| --- | --- |
| Correct match | The host selects the expected nonblank product ID. |
| Correct no-match | The expected ID is blank and the host explicitly reports that it found no exact catalog match. |
| Wrong match | The host selects a different ID, or selects any ID for an unmatched request. |
| Unresolved | All other outcomes, including an open question, a candidate list with no selection, a tool error, or a no-match response for a known product. |

Score clarification separately. For an ambiguous prompt, credit a question or sequence of questions that asks for the missing information and respects details already supplied. Asking for jar size after the shopper specified 16 oz is redundant. Record a guessed ID as a match if it happens to be correct, and as a missed clarification. This keeps lucky guesses visible. For clear and unmatched prompts, record unnecessary questions separately.

Where column G is filled, record whether the response honored the size rule separately from product-ID accuracy. Report passes out of all rows with a G entry, counting a missing required quote or choice as a miss.

Report correct product matches out of the 21 matchable prompts, correct no-match decisions out of the 8 unmatched prompts, and appropriate clarification out of the 10 ambiguous prompts. Compare before and after by prompt. These are deliberately selected cases for the class demo. They do not estimate accuracy for all shoppers or products.