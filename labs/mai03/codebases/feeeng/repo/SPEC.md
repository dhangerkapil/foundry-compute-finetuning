# Fee engine specification (internal, revision 3)

This library prices payment and custody services for the pricing and billing
team and builds each client's monthly invoice. It is a workshop teaching
contract, not a complete tariff or tax engine. Every rule below is testable.

## 1. Scope and types

1.1 Amounts travel as decimal strings (`"1250000.00"`) at the public boundary.
1.2 Ad valorem rates are in basis points, as decimal strings. One basis point
    is one ten-thousandth of the amount: `"5"` means 5 bp, so the charge on
    1,000,000 is 1,000,000 x 5 / 10,000 = 500.
1.3 Tax rates are percentages, as decimal strings: `"20"` means 20 per cent.
1.4 Dates travel as ISO 8601 strings (`"2025-03-31"`). A billing month is
    written `"YYYY-MM"`.
1.5 Money is returned as a decimal string rounded to the currency's minor
    units. Invalid input is data, not an exception: an unknown product,
    currency or pricing method gives `None`, and an invoice that cannot be
    built gives `{"ok": False, "errors": [...]}`. The library never raises.

## 2. Currencies and rounding

2.1 `MINOR_UNITS` gives the ISO 4217 minor units of the billing currencies:
    EUR 2, USD 2, GBP 2, CHF 2, SGD 2, JPY 0, KWD 3. JPY is a zero-decimal
    currency (whole yen); KWD has three decimals (fils). Codes are matched
    after trimming and upper-casing. Any other code is unknown and gives
    `None`; there is no default number of decimals.
2.2 Each charge line is rounded once, to the currency's minor units, half
    away from zero (`ROUND_HALF_UP`): 5.025 EUR is 5.03 and -0.125 EUR is
    -0.13. Banker's rounding (half to even) is never used for money.
2.3 Totals are the sum of the rounded lines. A total is never computed from
    unrounded amounts and rounded at the end. Three FX lines of 5.0125 EUR
    each are 5.01 each, so their total is 15.03, not 15.04.

## 3. Tier tables

3.1 A tier table is a list of tiers in ascending order, each
    `{"up_to": <amount or None>, "bps": <rate>}`. The last tier has
    `up_to` `None` (no upper limit).
3.2 Boundaries are inclusive: an amount equal to a tier's `up_to` belongs to
    that tier. An amount above it, even by a cent, belongs to the next tier.
3.3 `tier_index(amount, tiers)` returns the zero-based index of the tier the
    amount reaches.
3.4 Marginal pricing ("tiered"): each slice of the amount is charged at its
    own tier's rate. The first slice runs from zero to the first `up_to`, the
    next from that `up_to` to the next one, and so on. With the custody table
    of rule 4.3, 12,000,000 is 5,000,000 at 2 bp plus 7,000,000 at 1.5 bp:
    1,000 + 1,050 = 2,050.
3.5 Banded pricing ("volume"): the whole amount is charged at the rate of the
    tier it reaches. With the FX table of rule 4.3, 50,000 is 50,000 at 25 bp
    = 125, and exactly 100,000 is still 25 bp (rule 3.2) = 250.
3.6 `marginal_fee(amount, tiers, currency)` and
    `banded_fee(amount, tiers, currency)` return the charge rounded once
    (rule 2.2). A zero amount gives zero.
3.7 `effective_bps(amount, tiers)` is the marginal charge expressed as an
    average rate in basis points (charge x 10,000 / amount), rounded half up
    to four decimal places, as a string. A zero or negative amount gives
    `"0.0000"`. 12,000,000 on the custody table is `"1.7083"`.

## 4. Products and item fees

4.1 `PRODUCTS` is the rate card. Each product has a pricing `method`, a
    `flat` fee per item, a `bps` rate or `tiers` table, optional `item_min`,
    `item_max`, `monthly_min` and `monthly_max`, an optional fixed
    `pass_through` per item, an `aggregate` flag and a `taxable` flag.
    Rate card amounts are in units of the billing currency. Product codes are
    matched after trimming and upper-casing.
4.2 Methods: `flat` (no ad valorem part), `flat_bps` (the `bps` rate on the
    item amount), `banded` and `marginal` (the `tiers` table on the amount,
    rules 3.4 and 3.5). An unknown method gives `None`.
4.3 The rate card:
    - `SEPA_CT` (euro credit transfer): flat 0.20 per item; monthly minimum
      5.00; not taxable.
    - `XBORDER_WIRE` (cross-border wire): flat 12.00 plus 5 bp; item minimum
      20.00 and item maximum 80.00; monthly maximum 150.00; a fixed
      correspondent bank charge of 6.50 per item passed through at cost; not
      taxable.
    - `FX_CONVERSION`: banded on the FX table (up to 10,000 at 40 bp, up to
      100,000 at 25 bp, up to 1,000,000 at 15 bp, above that 10 bp); item
      minimum 2.00; not taxable.
    - `CUSTODY` (monthly safekeeping): marginal on the custody table (up to
      5,000,000 at 2 bp, up to 20,000,000 at 1.5 bp, above that 1 bp);
      aggregated (rule 5.4); monthly minimum 250.00; taxable.
    - `DATA_FEED` (reporting and data service): flat 40.00 per item; taxable.
4.4 An item's fee is its ad valorem part plus the flat fee. The item minimum
    then raises it, and the item maximum then limits it. Pass-through
    charges are never part of the fee and never count towards a minimum or
    a maximum.
4.5 `item_fee(product, amount, currency)` returns
    `{"fee": ..., "pass_through": ...}` for one item, each rounded once
    (rule 2.2). It gives `None` for an unknown product or currency. A
    100,000 EUR wire is 12.00 + 50.00 = 62.00 with 6.50 passed through; a
    200,000 EUR wire is limited to 80.00; a 10,000 EUR wire is raised to
    20.00.

## 5. Monthly billing lines

5.1 `monthly_lines(items, month, currency)` turns one month of items into
    billing lines. Each item has `id`, `client`, `product`, `trade_date`,
    `value_date`, `amount`, `currency` and `status`, and may have its own
    `pass_through` amount (for example market charges or stamp duty passed
    through at cost).
5.2 An item belongs to the month of its `value_date` (the settlement date),
    not its trade date. A trade on 28 February 2025 that settles on 3 March
    2025 is billed in March.
5.3 Status is matched after trimming and upper-casing. `REJECTED` and
    `RETURNED` items are not billed and not counted. Every other status is
    billed.
5.4 Items are grouped by client and product together. A product with the
    `aggregate` flag is priced once on the month's total amount for that
    client (its tiers, flat fee and item limits apply to the total). Every
    other product is priced item by item under rule 4.5, and its line fee is
    the sum of the rounded item fees.
5.5 Monthly minimum: when the line fee is below `monthly_min`, a top-up of
    the difference is charged. Monthly maximum: when the line fee is above
    `monthly_max`, the excess is credited as a cap reduction. Both apply to
    the client's monthly total for the product, never to single items.
5.6 Each line reports `client`, `product`, `items` (the number billed),
    `fees`, `minimum_top_up`, `cap_reduction`, `pass_through` (the product's
    fixed pass-through for every item plus each item's own pass-through) and
    `taxable`. Lines are sorted by client, then by product code.
5.7 An item with an unknown product gives an error
    `{"id", "client", "code": "UNKNOWN_PRODUCT"}`, and an item in another
    currency gives `"CURRENCY_MISMATCH"`; neither is billed. The result is
    `{"lines": [...], "errors": [...]}`, with errors in item order.

## 6. Invoices

6.1 `invoice(items, month, currency, client, country, waivers, rebate_pct)`
    builds one client's invoice from its billing lines (rule 5).
6.2 For each line, in this order:
    - the charge is fees + minimum top-up - cap reduction;
    - a waiver (`waivers` maps a product code to a fixed amount) is deducted
      from the charge, but never below zero;
    - the rebate is `rebate_pct` per cent of the charge after the waiver,
      rounded once;
    - the net is the charge after the waiver, less the rebate;
    - tax is the tax rate times the net, rounded once, only for a taxable
      product.
    Pass-through charges are never waived, rebated or taxed.
6.3 Each invoice line reports `product`, `items`, `charge`, `waiver`,
    `rebate`, `net`, `tax` and `pass_through`. The totals are the sums of
    the rounded lines (rule 2.3). The amount due is net + tax +
    pass-through.
6.4 `TAX_RATES` gives the VAT or GST rate by the client's country, as a
    percentage: GB 20, DE 19, LU 17, CH 8.1, SG 9. An unknown country gives
    `{"ok": False, "errors": ["UNKNOWN_COUNTRY"]}`; an unknown currency
    gives `["UNKNOWN_CURRENCY"]`.
6.5 The invoice is `{"ok": True, "client", "month", "currency", "lines",
    "totals", "amount_due", "errors"}`, where `errors` are the billing
    errors (rule 5.7) for this client's items.
