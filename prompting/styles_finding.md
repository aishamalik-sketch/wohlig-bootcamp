# Prompt Styles Evaluation: Zero-shot vs Few-shot vs Role-based

**Model:** `gemini-3.5-flash-lite` (temperature 0) | **Dataset:** 30 synthetic support tickets, 8 categories | **Date:** 3 Dec 2026

> Note: `gemini-2.5-flash` is no longer available to new API keys, and the newest full Flash model is limited to 5 requests/min on the free tier, so the current Flash-Lite model was used.

## Accuracy
| Style | Correct / 30 | Accuracy |
|---|---|---|
| Zero-shot | 30 | 100.0% |
| Few-shot | 28 | 93.3% |
| Role-based | 29 | 96.7% |

All three styles agreed on 27 of 30 tickets. No ticket was missed by every style.

## Where each style won
Only 3 tickets split the styles, so these are all the examples there are.

| Ticket | Text | Truth | Zero | Few | Role | Winner(s) |
|---|---|---|---|---|---|---|
| T04 | I was charged twice for the same order and I want one of the charges refunded. | Refund | Refund ✅ | Payment ❌ | Refund ✅ | Zero, Role |
| T12 | My account is locked after too many attempts. How do I unlock it? | Login | Login ✅ | Account ❌ | Login ✅ | Zero, Role |
| T16 | The invoice shows the wrong GST amount for my purchase. | Payment | Payment ✅ | Payment ✅ | Refund ❌ | Zero, Few |

- **Zero-shot** won all 3 splits.
- **Few-shot** won T16 (stayed literal: billing error → Payment).
- **Role-based** won T04 and T12 ("main underlying need" pushed it to Refund and Login).

## Where each style failed
- **Zero-shot:** no failures on this dataset.
- **Few-shot:** T04 (Payment): the "card declined" example taught it that money and charge words mean Payment, so it missed the refund request. T12 (Account): the word "account" outweighed the login context, because there is no Account example in the few-shot set.
- **Role-based:** T16 (Refund): "think about the underlying need" made it guess that the customer wants money back, when the ticket only reports a billing error.

**Pattern:** every error is a boundary case between two nearby categories (Payment/Refund, Login/Account). Clear-cut tickets were 100% correct for every style.

## Conclusion: when to use which
- **Zero-shot:** use first when the category names are self-explanatory and the model is strong. Here it was the best and cheapest (shortest prompt). It is the baseline every other style should beat.
- **Few-shot:** use when categories have house-specific rules the names don't convey, or the output format must be exact. Examples bias the model, so choose them carefully: cover every category, especially the confusable pairs (e.g. add a "double charge → Refund" and a "locked account → Login" example). Unbalanced examples caused both of its errors here.
- **Role-based:** use when the task needs judgement or intent ("what does the customer really want?"). That helped on T04 but over-interpreted T16. Pair it with explicit tie-break rules for ambiguous pairs.
- **Caveat:** with 30 tickets, a 1-ticket difference is 3.3 points, so these differences are not statistically meaningful. A larger, harder ticket set would separate the styles better.
