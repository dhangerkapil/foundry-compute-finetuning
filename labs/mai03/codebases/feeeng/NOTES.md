# Fee engine codebase: sources and limitations

This is an original workshop codebase, written for the T92 optimizer split of
the MAI agent hill-climb. It is a teaching contract for a payments and custody
pricing team, not a complete tariff, billing or tax engine, and not tax
advice. No third-party code is copied. The hidden tests in `tests.json` are
written from `repo/SPEC.md`; their expected values were computed from the
reference in the grader's own interpreter and checked by hand against the
SPEC rules (for example 2,050.00 for 12,000,000 on the custody table,
5.025 rounding to 5.03, 15.03 for three 5.0125 lines, 1,800.00 net and
360.00 VAT after a 50.00 waiver and a 10 per cent rebate, and 166.05 Swiss
VAT on 2,050.00).

## Public sources for the conventions

- ISO 4217 currency codes and their minor units are maintained by SIX on
  behalf of ISO ([SIX data standards](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html);
  the page confirms SIX's role and the minor unit column). The specific
  entries used here (JPY 0, KWD 3) are UNVERIFIED against the current list.
- VAT and GST standard rates used in `TAX_RATES`:
  - United Kingdom 20 per cent ([GOV.UK VAT rates](https://www.gov.uk/vat-rates));
  - Germany 19 per cent and Luxembourg 17 per cent ([Your Europe, VAT rates](https://europa.eu/youreurope/business/taxation/vat/vat-rules-rates/index_en.htm));
  - Switzerland 8.1 per cent ([Swiss Federal Tax Administration, VAT rates](https://www.estv.admin.ch/estv/en/home/value-added-tax/vat-rates-switzerland.html));
  - Singapore 9 per cent ([IRAS, current GST rates](https://www.iras.gov.sg/taxes/goods-services-tax-(gst)/basics-of-gst/current-gst-rates)).
  Rates change; check the sources before reusing the table.
- The split between exempt payment products and taxable custody and data
  services follows the broad shape of the EU VAT Directive (2006/112/EC,
  Article 135), which exempts payment and transfer services and excludes
  the management and safekeeping of securities from the securities
  exemption. UNVERIFIED here: the directive text could not be read during
  authoring, and real tax treatment depends on the country and the service.
- Marginal ("tiered") against banded ("volume") pricing, basis point ad
  valorem fees, per-item minimums and maximums, monthly minimums and caps,
  and pass-through of correspondent bank charges at cost are common in
  published bank and custodian fee schedules. UNVERIFIED: no single public
  schedule is cited, and every rate on this rate card is invented for the
  workshop.
- Billing on the settlement (value) date rather than the trade date is a
  design choice of this contract, stated in SPEC 5.2.

## Limitations

- One rate card applies to every billing currency, in units of that
  currency. Real rate cards are usually per currency and per client.
- Waivers are fixed amounts per product and rebates a single percentage per
  invoice; real agreements can be tiered, time-limited or volume-based.
- Tax is computed per line and rounded per line. Some tax authorities
  require tax on the invoice total instead; this contract does not.
- Items have no time zone or cut-off. A billing month is the calendar month
  of the ISO value date.
