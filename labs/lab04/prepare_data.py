"""Build original, deterministic finance repair tasks; no model-generated labels."""
from __future__ import annotations
import argparse
import ast
import hashlib
import inspect
import json
from pathlib import Path
import textwrap

from grader import Interpreter, evaluate, python_grader

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"data/packs/mai-code-repair"
VERSION="1.2.0"
# Audited before any model baseline. These assignments keep trivial algorithm
# variants in one split without relabelling the ten realistic scenarios.
SPLIT_OVERRIDES={
    "triangular_cross":"train", "fx_mid":"validation",
    "bankers_minor":"train", "currency_exponent":"validation",
    "add_business_days":"train", "is_business_day":"validation",
    "ratio_percentage":"train", "combined_ratio":"test",
    "extension_premium":"train", "policy_overlap_days":"test",
    "isin_check_digit":"train", "isin_valid":"train",
    "iban_remainder":"test", "iban_valid":"test", "fee_with_tax":"validation",
}
ALGORITHM_FAMILIES={
    "two_factor_multiplication":["convert_amount","triangular_cross"],
    "decimal_scale_and_round":["to_minor_units","bankers_minor"],
    "business_day_advancement":["t_plus_one","following_date","add_business_days"],
    "simple_loss_ratio_and_percentage":["paid_loss_ratio","ratio_percentage"],
    "proportional_premium":["endorsement_proration","extension_premium"],
    "luhn_and_isin_kernel":["luhn_valid","luhn_check_digit","isin_check_digit","isin_valid"],
    "iban_mod97_kernel":["iban_remainder","iban_valid","iban_check_digits"],
    "one_minus_or_plus_rate":["net_interest","fee_with_tax"],
}
PRE_AUDIT_CONTENT_SHA256="994ede237d288b1bec7a7302c2138965773ae44c1b0a109e5b32d75f95b4e0f6"
SYSTEM_V1_1=("Repair the single bug in this Python finance function. Preserve its public name and signature. "
        "Return only the complete corrected Python source, with needed imports, and make the smallest correct edit. "
        "Use ordinary assignments, arithmetic, comparisons, if/for/while, comprehensions and functions. "
        "Only datetime (date, timedelta), decimal (Decimal and rounding constants), and math (floor, ceil, isclose) imports are supported. "
        "No files, networking, introspection, decorators, async, classes, exception handling or dynamic execution. "
        "Use the stated workshop contract; it is not a complete financial standard.")
SYSTEM=(SYSTEM_V1_1 + " Module-level allowed imports may appear before or after function definitions. "
        "Passing functions as arguments to builtins, including sorted/min/max key functions, is unsupported. "
        "Each hidden test permits 20000 execution steps and 100000 cumulative expanded-value scan units.")


def specs():
    rows=[]
    def add(topic,name,args,contract,body,old,new,cases,imports=""):
        body=inspect.cleandoc(body).strip()
        reference=(imports+"\n" if imports else "")+f"def {name}({args}):\n"+textwrap.indent(body,"    ")+"\n"
        if reference.count(old)!=1:
            raise ValueError((name,"seed target count",old,reference.count(old)))
        buggy=reference.replace(old,new,1)
        hidden=[]
        for case in cases:
            # Labels come from execution of original formula code, not an LLM response.
            value=Interpreter(reference,name).run(case)
            hidden.append({"args":case,"expected":value})
        rows.append({"topic":topic,"function_name":name,"contract":contract,
                     "reference_code":reference,"buggy_code":buggy,"hidden_tests":hidden,
                     "seeded_edit":{"correct":old,"buggy":new}})

    dt="from datetime import date, timedelta"
    dec="from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_DOWN"
    add("day_count","actual_days","start, end","ISO dates; return end minus start in actual days. Same-day is zero.",
        "return (date.fromisoformat(end) - date.fromisoformat(start)).days", "end) -", "start) -",
        [["2024-02-28","2024-03-01"],["2025-01-01","2025-01-01"],["2025-12-31","2026-01-02"]],dt)
    add("day_count","act_360","days","Nonnegative actual day count; return ACT/360 fraction.",
        "return days / 360", "/ 360", "/ 365", [[0],[180],[366]])
    add("day_count","act_365_fixed","start, end","Ordered ISO dates; return actual day difference divided by fixed 365, including leap years.",
        "return (date.fromisoformat(end) - date.fromisoformat(start)).days / 365", "/ 365", "/ 366",
        [["2024-01-01","2025-01-01"],["2025-01-01","2025-07-02"],["2025-02-01","2025-02-01"]],dt)
    add("day_count","thirty_e_360","start, end","30E/360: clamp both day numbers to 30; numerator is 360*year delta + 30*month delta + day delta.",
        """a = date.fromisoformat(start)
        b = date.fromisoformat(end)
        return (360*(b.year-a.year) + 30*(b.month-a.month) + min(b.day,30)-min(a.day,30))/360""",
        "min(a.day,30)","a.day",[["2025-01-31","2025-02-28"],["2025-01-30","2025-03-31"],["2024-12-31","2025-01-31"]],dt)
    add("day_count","year_basis","year","Gregorian calendar basis: 366 if divisible by 4 except century years not divisible by 400; otherwise 365.",
        "return 366 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 365",
        "year % 400 == 0","year % 400 != 0",[[2000],[1900],[2024],[2025]])
    add("day_count","actual_actual_isda","start, end","Ordered ISO dates, start inclusive/end exclusive. Sum each calendar-year segment divided by that year's actual length.",
        """cursor = date.fromisoformat(start)
        finish = date.fromisoformat(end)
        total = 0.0
        while cursor < finish:
            boundary = date(cursor.year + 1,1,1)
            stop = min(boundary,finish)
            basis = (boundary-date(cursor.year,1,1)).days
            total += (stop-cursor).days/basis
            cursor = stop
        return total""", "basis = (boundary-date(cursor.year,1,1)).days","basis = 365",
        [["2023-12-31","2024-01-02"],["2024-01-01","2025-01-01"],["2025-03-01","2025-03-01"]],dt)
    add("day_count","portfolio_day_fractions","periods","Portfolio rows [start ISO,end ISO,basis 360 or 365]. Return each actual-day fraction in input order, with no inclusive-end adjustment.",
        """result = []
        for start,end,basis in periods:
            days = (date.fromisoformat(end)-date.fromisoformat(start)).days
            result.append(days/basis)
        return result""", "days/basis","(days+1)/basis",
        [[[["2024-02-28","2024-03-01",360],["2025-12-31","2026-01-02",365]]],[[]],[[["2025-01-01","2025-01-01",360]]]],dt)

    add("accrued_interest","money_market_accrual","principal, annual_rate, days","Simple interest on ACT/360. annual_rate is a decimal fraction; days is nonnegative.",
        "return principal * annual_rate * days / 360","/ 360","/ 365",[[100000,0.05,90],[500,0,30],[1000,0.1,0]])
    add("accrued_interest","coupon_accrual","face, annual_coupon, payments, elapsed, period_days","Coupon accrual = face*annual_coupon/payments * elapsed/period_days. Positive payments and period_days.",
        "return face * annual_coupon / payments * elapsed / period_days","/ payments","* payments",[[1000,0.06,2,90,180],[1000,0.04,4,0,90],[2000,0.03,1,365,365]])
    add("accrued_interest","dirty_price","clean, accrued","Clean price and accrued interest use the same currency per unit. Dirty price is their sum, including negative accrual.",
        "return clean + accrued","+ accrued","- accrued",[[98.5,1.2],[100,0],[101,-0.25]])
    add("accrued_interest","daily_balance_interest","balances, annual_rate","One closing balance per actual day; ACT/365 fixed. Sum each balance times daily rate.",
        "return sum(balances) * annual_rate / 365","sum(balances)","len(balances)",[[[1000,2000,1500],0.0365],[[],0.05],[[0,100],0]])
    add("accrued_interest","net_interest","gross, withholding_rate","Net interest = gross*(1-withholding_rate); rate in [0,1]. Preserve signed gross.",
        "return gross * (1 - withholding_rate)","1 - withholding_rate","withholding_rate",[[100,0.2],[50,0],[-100,0.3]])
    add("accrued_interest","ex_coupon_accrual","coupon, elapsed, period_days, ex_coupon","Accrue coupon*elapsed/period_days; when ex_coupon is true subtract one full coupon. Positive period_days.",
        "return coupon * elapsed / period_days - (coupon if ex_coupon else 0)","- (coupon if ex_coupon else 0)","+ (coupon if ex_coupon else 0)",[[30,170,180,True],[30,90,180,False],[30,180,180,True]])
    add("accrued_interest","amortizing_accrual","opening, annual_rate, segments","Segments [days,principal_repayment_at_end]. Accrue on opening balance during each segment using ACT/365 fixed, then subtract repayment. Repayments never exceed balance.",
        """balance = opening
        total = 0.0
        for days,repayment in segments:
            total += balance*annual_rate*days/365
            balance -= repayment
        return total""", "balance -= repayment","balance += repayment",[[1000,0.0365,[[10,200],[20,300]]],[1000,0.1,[]],[500,0.073,[[5,500],[5,0]]]])

    add("settlement","t_plus_one","trade_date, holidays","Return next business day strictly after ISO trade_date. Weekends Saturday/Sunday and exact ISO dates in holidays are closed.",
        """day = date.fromisoformat(trade_date)+timedelta(days=1)
        while day.weekday() >= 5 or day.isoformat() in holidays:
            day += timedelta(days=1)
        return day.isoformat()""","day.weekday() >= 5 or","day.weekday() >= 5 and",
        [["2025-07-03",["2025-07-04"]],["2025-01-08",[]],["2025-12-31",["2026-01-01"]]],dt)
    add("settlement","is_business_day","value, holidays","ISO date is a business day iff Monday-Friday and absent from the supplied holiday calendar.",
        "return date.fromisoformat(value).weekday() < 5 and value not in holidays","value not in holidays","value in holidays",
        [["2025-01-06",[]],["2025-01-04",[]],["2025-01-01",["2025-01-01"]]],dt)
    add("settlement","following_date","value, holidays","Following convention: return input ISO date if business day, else advance until open.",
        """day = date.fromisoformat(value)
        while day.weekday() >= 5 or day.isoformat() in holidays:
            day += timedelta(days=1)
        return day.isoformat()""","day = date.fromisoformat(value)","day = date.fromisoformat(value)+timedelta(days=1)",
        [["2025-01-06",[]],["2025-01-04",[]],["2025-01-01",["2025-01-01"]]],dt)
    add("settlement","business_days_between","start, end, holidays","Count open days strictly after start through end inclusive; ordered ISO dates.",
        """day = date.fromisoformat(start)+timedelta(days=1)
        end_day = date.fromisoformat(end)
        count = 0
        while day <= end_day:
            if day.weekday() < 5 and day.isoformat() not in holidays:
                count += 1
            day += timedelta(days=1)
        return count""","while day <= end_day:","while day < end_day:",
        [["2025-01-03","2025-01-06",[]],["2025-01-01","2025-01-01",[]],["2025-07-03","2025-07-07",["2025-07-04"]]],dt)
    add("settlement","add_business_days","start, lag, holidays","Nonnegative business-day lag strictly after ISO start; lag zero returns start unchanged even if closed.",
        """day = date.fromisoformat(start)
        remaining = lag
        while remaining > 0:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in holidays:
                remaining -= 1
        return day.isoformat()""","remaining -= 1","remaining += 1",
        [["2025-01-03",2,[]],["2025-01-04",0,[]],["2025-07-03",1,["2025-07-04"]]],dt)
    add("settlement","modified_following","value, holidays","Advance to next open date unless it leaves the original month; then retreat from original date to preceding open date.",
        """original = date.fromisoformat(value)
        day = original
        while day.weekday() >= 5 or day.isoformat() in holidays:
            day += timedelta(days=1)
        if day.month != original.month:
            day = original
            while day.weekday() >= 5 or day.isoformat() in holidays:
                day -= timedelta(days=1)
        return day.isoformat()""","day.month != original.month","day.month == original.month",
        [["2025-05-31",[]],["2025-01-04",[]],["2025-01-31",[]]],dt)
    add("settlement","cutoff_settlement","trade_date, minute, cutoff, holidays","Workshop market contract: trades at or after cutoff roll to next open trade date. Then settle T+1 on supplied calendar. Input trade_date is open; minute and cutoff are minutes after midnight.",
        """day = date.fromisoformat(trade_date)
        lag = 2 if minute >= cutoff else 1
        while lag > 0:
            day += timedelta(days=1)
            if day.weekday() < 5 and day.isoformat() not in holidays:
                lag -= 1
        return day.isoformat()""","minute >= cutoff","minute > cutoff",
        [["2025-07-03",960,960,["2025-07-04"]],["2025-01-06",959,960,[]],["2025-01-06",1000,960,[]]],dt)

    luhn="""total = 0
    for index,char in enumerate(reversed(number)):
        value = int(char)
        if index % 2 == 1:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0"""
    add("check_digits","luhn_valid","number","Nonempty ASCII decimal string including check digit. Validate Luhn, doubling every second digit from the right.",luhn,"index % 2 == 1","index % 2 == 0",[["79927398713"],["79927398714"],["0"],["18"]])
    add("check_digits","luhn_check_digit","prefix","Nonempty ASCII digits without check digit. Return the appended Luhn check digit as one-character string.",
        """total = 0
        for index,char in enumerate(reversed(prefix)):
            value = int(char)
            if index % 2 == 0:
                value *= 2
                if value > 9:
                    value -= 9
            total += value
        return str((-total) % 10)""","(-total) % 10","total % 10",[["7992739871"],["12345"],["0"]])
    add("check_digits","iban_remainder","iban","Uppercase ASCII IBAN with no spaces. Move first four chars to end, expand A=10..Z=35, and return mod 97.",
        """moved = iban[4:] + iban[:4]
        digits = ''
        for char in moved:
            digits += str(ord(char)-55) if char.isalpha() else char
        return int(digits) % 97""","iban[4:] + iban[:4]","iban[:4] + iban[4:]",[["GB82WEST12345698765432"],["DE89370400440532013000"],["GB00WEST12345698765432"]])
    add("check_digits","iban_valid","iban","Remove ASCII spaces and uppercase. Return checksum validity only: mod-97 remainder must be 1. Inputs have valid country/length shape; this is not a registry check.",
        """value = iban.replace(' ','').upper()
        moved = value[4:] + value[:4]
        digits = ''
        for char in moved:
            digits += str(ord(char)-55) if char.isalpha() else char
        return int(digits) % 97 == 1""","% 97 == 1","% 97 == 0",[["gb82 west 1234 5698 7654 32"],["DE89370400440532013000"],["GB00WEST12345698765432"]])
    add("check_digits","isin_check_digit","prefix","Eleven uppercase ASCII alphanumeric ISIN characters without check digit. Expand A=10..Z=35, then append Luhn check digit.",
        """digits = ''
        for char in prefix:
            digits += str(ord(char)-55) if char.isalpha() else char
        total = 0
        for index,char in enumerate(reversed(digits)):
            value = int(char)
            if index % 2 == 0:
                value *= 2
                if value > 9:
                    value -= 9
            total += value
        return str((-total)%10)""","value -= 9","value -= 8",[["US037833100"],["GB000263494"],["US594918104"]])
    add("check_digits","isin_valid","isin","Twelve uppercase ASCII alphanumeric characters with final numeric check digit. Expand letters then validate Luhn over all expanded digits.",
        """digits = ''
        for char in isin:
            digits += str(ord(char)-55) if char.isalpha() else char
        total = 0
        for index,char in enumerate(reversed(digits)):
            value = int(char)
            if index % 2 == 1:
                value *= 2
                if value > 9:
                    value -= 9
            total += value
        return total % 10 == 0""","ord(char)-55","ord(char)-54",[["US0378331005"],["GB0002634946"],["US0378331006"]])
    add("check_digits","iban_check_digits","country, bban","Uppercase two-letter country plus uppercase alphanumeric BBAN. Compute 98 - mod97(BBAN + country + '00'); return exactly two digits.",
        """digits = ''
        for char in bban+country+'00':
            digits += str(ord(char)-55) if char.isalpha() else char
        value = 98-int(digits)%97
        return ('0' if value < 10 else '')+str(value)""","98-int(digits)%97","97-int(digits)%97",[["GB","WEST12345698765432"],["DE","370400440532013000"],["FR","20041010050500013M02606"]])

    add("minor_rounding","currency_exponent","currency","Workshop ISO 4217 subset: JPY=0, USD/EUR/GBP=2, KWD/BHD=3. Input is one of these uppercase codes.",
        "return {'JPY':0,'USD':2,'EUR':2,'GBP':2,'KWD':3,'BHD':3}[currency]","'KWD':3","'KWD':2",[["JPY"],["USD"],["KWD"],["BHD"]])
    add("minor_rounding","to_minor_units","amount, exponent","Decimal amount string and integer exponent 0..3. Scale then round HALF_UP to integer minor units, including negative ties.",
        "return int((Decimal(amount)*Decimal(10)**exponent).quantize(Decimal('1'),rounding=ROUND_HALF_UP))","rounding=ROUND_HALF_UP","rounding=ROUND_DOWN",[["1.005",2],["-1.005",2],["12.4",0],["1.2345",3]],dec)
    add("minor_rounding","from_minor_units","minor, exponent","Integer signed minor units and exponent 0..3; return a numeric major-unit value.",
        "return minor / (10 ** exponent)","/ (10 ** exponent)","* (10 ** exponent)",[[123,2],[-1234,3],[42,0]])
    add("minor_rounding","rounded_invoice","amounts, exponent","Round each decimal amount string separately HALF_UP to minor units, then sum integers.",
        """total = 0
        for amount in amounts:
            total += int((Decimal(amount)*Decimal(10)**exponent).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
        return total""","total += int","total = int",[[["1.005","2.005"],2],[[],2],[["-0.005","0.015"],2]],dec)
    add("minor_rounding","bankers_minor","amount, exponent","Scale decimal amount and round HALF_EVEN to integer minor units.",
        "return int((Decimal(amount)*Decimal(10)**exponent).quantize(Decimal('1'),rounding=ROUND_HALF_EVEN))","rounding=ROUND_HALF_EVEN","rounding=ROUND_HALF_UP",[["1.005",2],["1.015",2],["-1.005",2]],dec)
    add("minor_rounding","allocate_minor","total, parts","Nonnegative integer minor units, positive number of parts. Equal integer shares with one extra unit to first remainder parts; shares must sum to total.",
        "return [total//parts + (1 if index < total%parts else 0) for index in range(parts)]","index < total%parts","index <= total%parts",[[10,3],[0,4],[12,3]])
    add("minor_rounding","currency_invoice_minor","lines","Rows [currency,decimal amount]. Sum separately by currency after HALF_UP per-line rounding. JPY=0, USD/EUR=2, KWD=3. Return code to signed integer minor total.",
        """exponents = {'JPY':0,'USD':2,'EUR':2,'KWD':3}
        totals = {}
        for currency,amount in lines:
            scale = Decimal(10)**exponents[currency]
            minor = int((Decimal(amount)*scale).quantize(Decimal('1'),rounding=ROUND_HALF_UP))
            totals[currency] = totals.get(currency,0)+minor
        return totals""","totals.get(currency,0)+minor","minor",[[[["USD","1.005"],["USD","2.005"],["KWD","1.2345"]]],[[]],[[["JPY","-1.5"],["EUR","0.005"]]]],dec)

    add("fx_rates","cross_quote","base_per_usd, quote_per_usd","Both positive quotes are currency units per USD. Return quote-currency units per base-currency unit.",
        "return quote_per_usd / base_per_usd","quote_per_usd / base_per_usd","base_per_usd / quote_per_usd",[[0.8,150],[1,0.9],[2,2]])
    add("fx_rates","invert_market","bid, ask","Positive base/quote bid <= ask; return reciprocal market [1/ask,1/bid] in opposite orientation.",
        "return [1/ask, 1/bid]","[1/ask, 1/bid]","[1/bid, 1/ask]",[[1.1,1.2],[2,2],[0.5,0.6]])
    add("fx_rates","convert_amount","amount, rate","rate is target units per source unit; return signed amount in target units, unrounded.",
        "return amount * rate","* rate","/ rate",[[100,1.2],[-50,0.8],[0,150]])
    add("fx_rates","fx_mid","bid, ask","Return arithmetic midpoint of positive bid <= ask.",
        "return (bid+ask)/2","/2","/3",[[1.1,1.2],[1,1],[149,151]])
    add("fx_rates","triangular_cross","a_per_b, b_per_c","Positive rates A per B and B per C. Return A per C.",
        "return a_per_b * b_per_c","* b_per_c","/ b_per_c",[[1.2,0.8],[150,1.1],[1,1]])
    add("fx_rates","cross_bid_ask","base_bid, base_ask, quote_bid, quote_ask","Both markets quote currency units per USD. Return quote per base [quote_bid/base_ask, quote_ask/base_bid]. Positive ordered bid/ask pairs.",
        "return [quote_bid/base_ask, quote_ask/base_bid]","quote_bid/base_ask","quote_bid/base_bid",[[0.8,0.81,150,151],[1,1,2,2],[0.9,1,1.1,1.2]])
    add("fx_rates","net_fx_settlement","cashflows, target, rates","Cashflows [currency,signed amount]. rates maps each non-target currency to target units per unit. Target cashflows need no rate. Return unrounded net target cash.",
        """total = 0.0
        for currency,amount in cashflows:
            total += amount if currency == target else amount*rates[currency]
        return total""","amount*rates[currency]","amount/rates[currency]",[[[["USD",100],["EUR",-50]],"USD",{"EUR":1.2}],[[],"USD",{}],[[["JPY",10000],["USD",-70]],"USD",{"JPY":0.0067}]])

    add("premium_proration","earned_premium","premium, elapsed, term","Straight-line earning; clamp elapsed into [0,term]. Positive term.",
        "return premium * min(term,max(0,elapsed)) / term","min(term,max(0,elapsed))","elapsed",[[1200,30,365],[1200,-2,365],[1200,400,365]])
    add("premium_proration","unearned_premium","premium, elapsed, term","Positive term; unearned premium equals premium times remaining clamped term share.",
        "return premium * (term-min(term,max(0,elapsed))) / term","term-min(term,max(0,elapsed))","min(term,max(0,elapsed))",[[1200,0,365],[1200,365,365],[1200,100,365]])
    add("premium_proration","endorsement_proration","annual_delta, remaining, year_days","Signed annual premium change times remaining/year_days. Nonnegative remaining <= positive year_days.",
        "return annual_delta * remaining / year_days","* remaining","* (year_days-remaining)",[[365,100,365],[-366,200,366],[100,0,365]])
    add("premium_proration","policy_overlap_days","policy_start, policy_end, window_start, window_end","Return actual overlap days between policy and reporting window. Both ISO intervals are start inclusive/end exclusive and individually ordered. Disjoint intervals return zero.",
        """start = max(date.fromisoformat(policy_start),date.fromisoformat(window_start))
        end = min(date.fromisoformat(policy_end),date.fromisoformat(window_end))
        return max(0,(end-start).days)""","end = min(","end = max(",[["2024-01-01","2025-01-01","2024-07-01","2024-08-01"],["2025-06-01","2025-06-02","2025-07-01","2025-08-01"],["2025-06-01","2025-06-02","2025-06-01","2025-06-02"]],dt)
    add("premium_proration","cancellation_refund","premium, elapsed, term, fee","Clamped pro-rata unearned premium less fixed fee; never refund below zero. Positive term, fee nonnegative.",
        "return max(0,premium*(term-min(term,max(0,elapsed)))/term-fee)","return max(0,","return min(0,",[[1200,180,360,25],[1200,360,360,25],[100,0,365,200]])
    add("premium_proration","extension_premium","old_premium, old_days, extra_days","Straight-line daily premium from original positive old_days, multiplied by extra nonnegative days.",
        "return old_premium / old_days * extra_days","/ old_days","/ (old_days+extra_days)",[[900,90,30],[365,365,0],[366,366,1]])
    add("premium_proration","dated_endorsements","policy_end, changes, year_days","Changes [effective ISO date,signed annual_delta]. End exclusive, no earning after policy_end. Return sum delta * max(0,end-effective days)/positive year_days.",
        """end = date.fromisoformat(policy_end)
        total = 0.0
        for effective,delta in changes:
            days = max(0,(end-date.fromisoformat(effective)).days)
            total += delta*days/year_days
        return total""","max(0,(end-date.fromisoformat(effective)).days)","(end-date.fromisoformat(effective)).days",[["2025-12-31",[["2025-07-01",365],["2026-01-02",100]],365],["2025-01-01",[],365],["2024-12-31",[["2024-01-01",-366]],366]],dt)

    add("loss_ratio","paid_loss_ratio","paid, earned","Paid loss/positive earned premium as a fraction, not percentage.",
        "return paid / earned","paid / earned","earned / paid",[[50,100],[0,100],[150,100]])
    add("loss_ratio","incurred_losses","paid, closing_reserve, opening_reserve","Period incurred losses = paid + closing reserve - opening reserve.",
        "return paid + closing_reserve - opening_reserve","- opening_reserve","+ opening_reserve",[[50,20,10],[0,0,0],[10,0,30]])
    add("loss_ratio","net_loss_ratio","gross_losses, recoveries, earned","(gross_losses-recoveries)/positive earned premium; recoveries reduce losses.",
        "return (gross_losses-recoveries)/earned","gross_losses-recoveries","gross_losses+recoveries",[[100,20,200],[0,0,100],[10,20,100]])
    add("loss_ratio","combined_ratio","losses, expenses, earned","Combined ratio = (losses + expenses)/positive earned premium.",
        "return (losses+expenses)/earned","losses+expenses","losses-expenses",[[60,30,100],[0,0,100],[90,20,100]])
    add("loss_ratio","aggregate_loss_ratio","rows","Rows [incurred,earned], each earned positive. Return ratio of sums; empty list returns None.",
        """if not rows:
            return None
        losses = sum(row[0] for row in rows)
        premium = sum(row[1] for row in rows)
        return losses/premium""","row[1] for row in rows","row[0] for row in rows",[[[[10,100],[90,300]]],[[]],[[[0,200],[20,100]]]])
    add("loss_ratio","ratio_percentage","losses, earned","Positive earned premium; return loss ratio percentage points, so equal losses/earned returns 100.",
        "return 100 * losses / earned","100 * losses","losses",[[50,100],[100,100],[0,100]])
    add("loss_ratio","calendar_incurred_ratio","rows","Rows [paid,opening_reserve,closing_reserve,earned]. Return sum(paid+closing-opening)/sum(earned). Each earned positive; empty rows returns None.",
        """if not rows:
            return None
        incurred = 0.0
        earned = 0.0
        for paid,opening,closing,premium in rows:
            incurred += paid+closing-opening
            earned += premium
        return incurred/earned""","paid+closing-opening","paid+opening-closing",[[[[50,20,30,100],[20,40,10,200]]],[[]],[[[0,0,0,100]]]])

    add("fee_tiers","flat_fee","amount, rate, minimum","Nonnegative amount/rate/minimum. Fee is larger of amount*rate and minimum.",
        "return max(amount*rate,minimum)","max(","min(",[[1000,0.01,5],[100,0.01,5],[0,0.01,0]])
    add("fee_tiers","capped_fee","amount, rate, cap","Nonnegative inputs. Fee is amount*rate capped at cap.",
        "return min(amount*rate,cap)","min(","max(",[[1000,0.01,5],[100,0.01,5],[0,0.01,5]])
    add("fee_tiers","two_tier_fee","amount, threshold, low_rate, high_rate","Marginal tiers: first threshold units at low_rate; only amount above threshold at high_rate. Nonnegative inputs.",
        "return min(amount,threshold)*low_rate + max(0,amount-threshold)*high_rate","max(0,amount-threshold)","amount",[[500,1000,0.01,0.005],[1500,1000,0.01,0.005],[0,1000,0.01,0.005]])
    add("fee_tiers","volume_fee","amount, threshold, low_rate, high_rate","Volume schedule: all units use high_rate when amount >= threshold, otherwise low_rate.",
        "return amount*(high_rate if amount >= threshold else low_rate)","amount >= threshold","amount > threshold",[[1000,1000,0.02,0.01],[999,1000,0.02,0.01],[2000,1000,0.02,0.01]])
    add("fee_tiers","progressive_fee","amount, bands","Sorted [upper_bound,cumulative_band_rate] rows, final bound >= amount. Each rate applies only to width consumed in that band. Nonnegative amount and ascending bounds.",
        """fee = 0.0
        lower = 0
        for upper,rate in bands:
            fee += max(0,min(amount,upper)-lower)*rate
            lower = upper
        return fee""","lower = upper","lower = 0",[[1500,[[1000,0.01],[5000,0.005]]],[500,[[1000,0.01],[5000,0.005]]],[0,[[1000,0.01]]]])
    add("fee_tiers","fee_with_tax","fee, tax_rate","Nonnegative tax rate as fraction. Return fee including tax.",
        "return fee*(1+tax_rate)","1+tax_rate","tax_rate",[[100,0.2],[100,0],[0,0.1]])
    add("fee_tiers","account_fee_schedule","balances, threshold, low_rate, high_rate, account_cap","Apply marginal two-tier fee and cap separately to each nonnegative account balance, then sum. Do not pool account balances before capping.",
        """total = 0.0
        for balance in balances:
            fee = min(balance,threshold)*low_rate+max(0,balance-threshold)*high_rate
            total += min(fee,account_cap)
        return total""","total += min(fee,account_cap)","total = min(fee,account_cap)",[[[500,1500],1000,0.01,0.005,10],[[],1000,0.01,0.005,10],[[5000,100],1000,0.01,0.005,20]])

    add("iso_mapping","map_payment_ids","record","Workshop ISO 20022-style input keys MsgId and EndToEndId. Output message_id and end_to_end_id respectively; missing keys become UNKNOWN.",
        "return {'message_id':record.get('MsgId','UNKNOWN'),'end_to_end_id':record.get('EndToEndId','UNKNOWN')}","record.get('EndToEndId','UNKNOWN')","record.get('MsgId','UNKNOWN')",[[{"MsgId":"M-1","EndToEndId":"E-9"}],[{}],[{"EndToEndId":"E-1"}]])
    add("iso_mapping","map_parties","record","Input Dbtr and Cdtr are party names; output debtor and creditor preserving values, missing as UNKNOWN.",
        "return {'debtor':record.get('Dbtr','UNKNOWN'),'creditor':record.get('Cdtr','UNKNOWN')}","record.get('Cdtr','UNKNOWN')","record.get('Dbtr','UNKNOWN')",[[{"Dbtr":"Payer A","Cdtr":"Payee B"}],[{}],[{"Cdtr":"Payee C"}]])
    add("iso_mapping","map_amount","record","Input IntrBkSttlmAmt is decimal string and Ccy uppercase code; output amount and currency without numeric coercion; missing as UNKNOWN.",
        "return {'amount':record.get('IntrBkSttlmAmt','UNKNOWN'),'currency':record.get('Ccy','UNKNOWN')}","record.get('Ccy','UNKNOWN')","'USD'",[[{"IntrBkSttlmAmt":"10.00","Ccy":"EUR"}],[{}],[{"Ccy":"JPY"}]])
    add("iso_mapping","map_status","code","Workshop status map: ACSC=settled, RJCT=rejected, PDNG=pending, other=UNKNOWN. This is a teaching subset, not complete ISO processing.",
        "return {'ACSC':'settled','RJCT':'rejected','PDNG':'pending'}.get(code,'UNKNOWN')","'RJCT':'rejected'","'RJCT':'settled'",[["ACSC"],["RJCT"],["PDNG"],["ZZZZ"]])
    add("iso_mapping","map_agent_bics","record","DbtrAgt/CdtrAgt nested objects carry BICFI. Return debtor_bic/creditor_bic; missing objects or keys become UNKNOWN.",
        "return {'debtor_bic':record.get('DbtrAgt',{}).get('BICFI','UNKNOWN'),'creditor_bic':record.get('CdtrAgt',{}).get('BICFI','UNKNOWN')}","record.get('CdtrAgt',{})","record.get('DbtrAgt',{})",[[{"DbtrAgt":{"BICFI":"AAAAUS00"},"CdtrAgt":{"BICFI":"BBBBGB00"}}],[{}],[{"CdtrAgt":{}}]])
    add("iso_mapping","map_charges","code","Workshop charge bearer map: DEBT=debtor, CRED=creditor, SHAR=shared, SLEV=service_level, otherwise UNKNOWN.",
        "return {'DEBT':'debtor','CRED':'creditor','SHAR':'shared','SLEV':'service_level'}.get(code,'UNKNOWN')","'SHAR':'shared'","'SHAR':'debtor'",[["SHAR"],["CRED"],["SLEV"],["OTHER"]])
    add("iso_mapping","reconcile_status_batch","transactions","Each transaction has EndToEndId, TxSts and optional StsRsn. Return id/status/reason rows in order; only rejected (RJCT) rows retain reason; other reasons are None. Missing values use UNKNOWN.",
        """result = []
        statuses = {'ACSC':'settled','RJCT':'rejected','PDNG':'pending'}
        for transaction in transactions:
            code = transaction.get('TxSts','UNKNOWN')
            result.append({'id':transaction.get('EndToEndId','UNKNOWN'),'status':statuses.get(code,'UNKNOWN'),'reason':transaction.get('StsRsn','UNKNOWN') if code == 'RJCT' else None})
        return result""","code == 'RJCT'","code != 'RJCT'",[[[{"EndToEndId":"E-1","TxSts":"RJCT","StsRsn":"AC01"},{"EndToEndId":"E-2","TxSts":"ACSC","StsRsn":"ignored"}]],[[]],[[{"TxSts":"RJCT"}]]])
    return rows


def normalized_ast(source):
    tree=ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node,ast.FunctionDef):
            node.name="repair"
    return ast.dump(tree,include_attributes=False)


def algorithm_ast(source):
    """Alpha-normalize local names; retain operators, literals and library APIs."""
    tree=ast.parse(source)
    names={}
    keep={"int","float","str","bool","min","max","sum","len","range","enumerate","reversed",
          "date","timedelta","Decimal","ROUND_HALF_UP","ROUND_HALF_EVEN","ROUND_DOWN","ord"}
    class Normalize(ast.NodeTransformer):
        def visit_FunctionDef(self,node):
            node.name="function"
            return self.generic_visit(node)
        def visit_arg(self,node):
            names.setdefault(node.arg,"v"+str(len(names)))
            node.arg=names[node.arg]
            return node
        def visit_Name(self,node):
            if node.id not in keep:
                names.setdefault(node.id,"v"+str(len(names)))
                node.id=names[node.id]
            return node
    return ast.dump(Normalize().visit(tree),include_attributes=False)


def build(destination=OUT):
    destination=Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    records=specs()
    assert len(records)==70
    counts={}
    parts={"train":[],"validation":[],"test":[]}
    checks=[]
    for row in records:
        position=counts.get(row["topic"],0)
        counts[row["topic"]]=position+1
        split="train" if position<4 else "validation" if position==4 else "test"
        split=SPLIT_OVERRIDES.get(row["function_name"],split)
        cohort="realistic" if position==6 else "synthetic"
        row.update(id=f"mai-{row['topic']}-{position+1:02d}",split=split,cohort=cohort,
                   provenance="original deterministic workshop generator; not human gold")
        row["messages"]=[{"role":"system","content":SYSTEM},{"role":"user","content":row["contract"]+"\n\n"+row["buggy_code"]}]
        fixed=evaluate(row["reference_code"],row)
        bug=evaluate(row["buggy_code"],row)
        assert fixed["pass_at_1"],(row["id"],fixed)
        assert not bug["pass_at_1"],(row["id"],"seeded bug escaped",bug)
        checks.append({"id":row["id"],"reference_passed":fixed["passed"],"test_count":fixed["total"],"seeded_bug_outcome":bug["outcome"],"seeded_bug_passed":bug["passed"]})
        parts[split].append(row)
    parts["realistic"]=[r for r in parts["test"] if r["cohort"]=="realistic"]
    parts["probe_train"]=parts["train"][:10]
    assert {k:len(parts[k]) for k in ("train","validation","test","realistic")}=={"train":40,"validation":10,"test":20,"realistic":10}
    by_name={row["function_name"]:row for row in records}
    family_splits={family:sorted({by_name[name]["split"] for name in names}) for family,names in ALGORITHM_FAMILIES.items()}
    assert all(len(splits)==1 for splits in family_splits.values()),family_splits
    algorithm_splits={}
    for row in records:
        algorithm_splits.setdefault(algorithm_ast(row["reference_code"]),set()).add(row["split"])
    assert all(len(splits)==1 for splits in algorithm_splits.values()),"renamed equivalent algorithm crosses splits"
    exact_tests={}
    for row in records:
        key=json.dumps(row["hidden_tests"],sort_keys=True)
        exact_tests.setdefault(key,set()).add(row["split"])
    assert all(len(splits)==1 for splits in exact_tests.values()),"identical full test suite crosses splits"
    hashes={}
    for split,rows in parts.items():
        raw="".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows)
        path=destination/f"{split}.jsonl"
        path.write_text(raw,encoding="utf-8",newline="\n")
        hashes[path.name]=hashlib.sha256(raw.encode()).hexdigest()
    canonical=[normalized_ast(r["reference_code"]) for r in records]
    assert len(set(canonical))==70,"canonical function duplicate"
    preserved_content=hashlib.sha256(json.dumps(
        [{k:v for k,v in row.items() if k!="split"} for row in sorted(records,key=lambda row:row["id"])],
        sort_keys=True,separators=(",",":")).encode()).hexdigest()
    # Reconstruct only the prior system message to retain the historical split
    # audit. Everything else must match the original content exactly.
    original_prompt_rows=[]
    for row in sorted(records,key=lambda row:row["id"]):
        prior={k:v for k,v in row.items() if k!="split"}
        prior["messages"]=[{"role":"system","content":SYSTEM_V1_1},row["messages"][1]]
        original_prompt_rows.append(prior)
    original_prompt_content=hashlib.sha256(json.dumps(original_prompt_rows,
        sort_keys=True,separators=(",",":")).encode()).hexdigest()
    assert original_prompt_content==PRE_AUDIT_CONTENT_SHA256,"non-prompt content changed after split audit"
    manifest={"generator":"labs/lab04/prepare_data.py","version":VERSION,"seed":0,"randomness":"none",
              "counts":{k:len(parts[k]) for k in ("train","validation","test")},
              "derived_views":{k:len(parts[k]) for k in ("realistic","probe_train")},"unique_functions":70,"topic_counts":counts,
              "sha256":hashes,"test_cohorts":{"synthetic":10,"realistic":10},
              "split_policy":"Reviewed algorithm-family isolation. Explicit membership and closest-pair dispositions are in split-audit.json. Realistic file is a view of test, not 10 additional functions.",
              "provenance":"Original code and deterministic formula labels. No third-party code or proprietary-model responses used as labels.",
              "known_limits":["All cases are synthetic, including realistic scenarios; none is human gold.","Same topics occur across splits. Distinct functions are not a test of unseen financial domains.","Finance contracts are simplified and bounded, not comprehensive standards implementations.","Grader supports a bounded Python subset; unsupported syntax counts unsuccessful and is reported separately."]}
    (destination/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    audit={"revision":"1.1.0", "timing":"Before any base/tuned model quality evaluation. The admission probe used revision 1.0.0 and is not quality evidence.",
           "pre_audit_content_sha256":PRE_AUDIT_CONTENT_SHA256,"final_content_sha256_excluding_split":preserved_content,
           "post_split_content_sha256_with_original_prompt":original_prompt_content,
           "content_hash_definition":"Canonical JSON of all 70 rows sorted by ID, sort_keys=True and compact separators; remove only the split field. All prompts, contracts, source, tests, IDs, cohorts and provenance are included.",
           "subsequent_prompt_revision":{"version":VERSION,"changed_field":"messages[0].content",
               "reason":"Clarify callable-argument restrictions, late imports and deterministic work budgets after F83/F87.",
               "previous_system_sha256":hashlib.sha256(SYSTEM_V1_1.encode()).hexdigest(),
               "current_system_sha256":hashlib.sha256(SYSTEM.encode()).hexdigest(),
               "all_other_content_preserved":True,
               "verification":"Replacing only the system message with SYSTEM_V1_1 reproduces the pre-audit hash. Split memberships are still those audited in revision 1.1.0."},
           "definitions_preserved":70,"membership_changes":15,
           "membership":[{"id":r["id"],"function":r["function_name"],"split":r["split"],"cohort":r["cohort"],
                          "previous_split":"train" if int(r["id"].rsplit("-",1)[1])<5 else "validation" if int(r["id"].rsplit("-",1)[1])==5 else "test"} for r in records],
           "isolated_families":{family:{"members":names,"split":family_splits[family][0]} for family,names in ALGORITHM_FAMILIES.items()},
           "alpha_equivalent_algorithms_crossing_splits":0,"identical_complete_hidden_test_suites_crossing_splits":0,
           "alpha_distinct_algorithms":len(algorithm_splits),
           "closest_pairs_reviewed":[
               {"pair":["convert_amount","triangular_cross"],"decision":"Same multiplication after renaming arguments. Both train."},
               {"pair":["to_minor_units","bankers_minor"],"decision":"Only rounding mode differs. Both train."},
               {"pair":["t_plus_one","add_business_days"],"decision":"Lag parameter generalizes T+1. Both train, with following_date."},
               {"pair":["paid_loss_ratio","ratio_percentage"],"decision":"Percentage only rescales ratio. Both train."},
               {"pair":["endorsement_proration","extension_premium"],"decision":"Equivalent proportional formula with rearranged factors. Both train."},
               {"pair":["isin_check_digit","isin_valid"],"decision":"Shared expansion and Luhn kernel. All Luhn/ISIN tasks train; all IBAN tasks test."},
               {"pair":["net_interest","fee_with_tax"],"decision":"One sign changes discount to surcharge. Both validation."},
               {"pair":["coupon_accrual","ex_coupon_accrual"],"decision":"Retained across train/test: conditional subtraction of a full coupon adds ex-coupon entitlement behavior. This is composition of a shared accrual primitive, not a parameter-only variant."},
               {"pair":["add_business_days","cutoff_settlement"],"decision":"Retained train/realistic-test: explicit intraday cutoff changes effective trade day and requires equality-at-cutoff handling. Business-day traversal is a shared primitive. No code/test rows are copied across splits."},
               {"pair":["to_minor_units","currency_invoice_minor"],"decision":"Retained train/realistic-test: multiple currencies need currency-specific scales, per-line rounding and keyed accumulation. Scalar rounding is a shared primitive."},
               {"pair":["net_loss_ratio","combined_ratio"],"decision":"Retained train/test: recoveries reduce gross losses whereas expenses increase the combined ratio. Distinct contracts/operators; only arithmetic primitives shared."},
           ],
           "limits":["This is a code/contract audit, not a proof of semantic independence. Simple finance functions necessarily reuse arithmetic and calendar primitives.",
                     "No holdout claim is made for unseen finance domains. Report the small synthetic and realistic cohorts together, with paired uncertainty.",
                     "All ten original realistic tasks retain their cohort labels; none was relabelled to repair counts."]}
    (destination/"split-audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf-8")
    (destination/"validation.json").write_text(json.dumps({"status":"passed","reference_functions_passed":70,"seeded_bugs_detected":70,"canonical_unique":70,
        "alpha_equivalent_algorithms_crossing_splits":0,"identical_complete_hidden_test_suites_crossing_splits":0,"isolated_algorithm_families":8,"tests":checks},indent=2)+"\n",encoding="utf-8")
    (destination/"python_grader.json").write_text(json.dumps(python_grader(),indent=2)+"\n",encoding="utf-8")
    (destination/"README.md").write_text("""# MAI finance code-repair pack

This pack contains 70 original Python functions with one seeded edit each: 40 training, 10 validation and 20 test functions. The test file includes 10 simple synthetic tasks and 10 longer realistic scenarios. The realistic file is a filtered view of those 20 rows. It is not an extra split. All examples are synthetic and **not human gold**.

The generator writes expected outputs by interpreting original reference formulas. It does not use responses from proprietary models as labels. No third-party code is copied. The functions are original workshop material. **Licence:** this repository has not yet published a licence for its original workshop code. The pinned reference notebook supplies the RFT workflow pattern, not these functions ([reference workflow](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)).

Run `.venv/Scripts/python.exe labs/lab04/prepare_data.py` from the repository root. Generation is deterministic; seed 0 denotes no randomness. Generator version and SHA-256 hashes are in [manifest.json](manifest.json). [validation.json](validation.json) records that every reference passes every hidden test and every seeded bug fails at least one.

Each JSONL row has messages, an explicit function contract, buggy and reference source, hidden tests, a topic, a split and a cohort. **Only messages go to the repair model.** The reference and tests are visible to the grader and workshop reviewers, not to the repair prompt. Train and validation rows are uploaded separately. Never upload test or realistic rows for training. probe_train contains the first 10 training rows for the admission check only. [split-audit.json](split-audit.json) records every function's membership, eight algorithm families kept together, and the closest-pair review. Split revision 1.1.0 groups renamed/parameter-only variants before any model quality evaluation. The earlier admission probe used revision 1.0.0 and cannot establish model quality on this final test set.

Revision 1.2.0 clarifies the system prompt after grader review. All function contracts, source, hidden tests, split memberships and cohort labels are unchanged. The split audit records the current content hash and verifies the historical hash after replacing only the system message. All JSONL hashes change with that prompt clarification. Future baseline and tuned runs must use the same revised prompt and grader. Earlier remote grader receipts describe the earlier source; this revision requires a fresh compatibility check by the cloud task owner.

The grader runs a bounded AST interpreter, never Python exec or eval on candidate text. It supports common expressions, assignments, loops, comprehensions, functions and selected datetime/decimal/math operations. It has no filesystem, network, environment or object-introspection API. Unsupported syntax and execution limits are reported separately from wrong results and count as unsuccessful repairs in pass@1. This limited interpreter is not a claim that all valid Python is supported. Imports and syntax limits are stated in the frozen system prompt.

Each hidden test has a 20000-step execution budget and a separate 100000-unit cumulative value-scan budget. Containers charge each expanded element, including repeated references; strings and ranges charge their lengths. This bounds repeated scan work deterministically; it is not a guaranteed wall-clock deadline on every host. Static checks reject invalid loop control, duplicate parameter names and repeated call keywords even in uncalled helpers. Allowed module imports resolve at function-call time, including imports after a definition. Callable arguments to builtins, such as `sorted(xs, key=abs)`, are an explicit evaluator limitation and report `unsupported_syntax`. [tests-receipt.json](tests-receipt.json) records the current regression count, source hashes and observed timings.

Reward is zero unless every hidden test passes. A successful repair earns 1.0 minus an edit penalty of at most 0.05. A one-line edit has no penalty; larger line changes are penalized proportionally. Partial test success is diagnostic only and never earns training reward, so echoing unchanged buggy code earns zero. This is deliberately sparse reward; base-model calibration must check whether enough successful repairs exist to learn from. pass@1 means all hidden tests pass on the first response, independently of the edit penalty. No response retries are allowed for a low score.

The finance rules are explicit teaching contracts, not comprehensive implementations or financial advice. Calendar dates and holiday lists are synthetic. The ISO 4217 subset is JPY, USD, EUR, GBP, KWD and BHD; confirm currency metadata for any real use ([SIX currency-code maintenance](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html)). ISO 20022 mappings are original simplified examples, not official message schemas ([ISO 20022 catalogue](https://www.iso20022.org/iso-20022-message-definitions); link refresh UNVERIFIED, HTTP 403 on 11 December 2026). Luhn, IBAN and ISIN fixtures are checksum demonstrations, not real accounts or holdings.

Limitations: ten examples per heldout cohort give wide confidence intervals. Topics and arithmetic/calendar primitives are shared between splits; generalization to unseen domains is unmeasured. The realistic scenarios are still authored examples, not independent customer evidence. The split audit explains retained composition tasks; exact/renamed algorithm checks do not prove semantic independence. The total of 70 follows the disjoint 40/10/20 specification.

## Sources

- [Pinned RFT code-repair workflow](https://github.com/microsoft-foundry/fine-tuning/tree/295bda3136a2bbc8d3c095d23ca65ae5c3c7e9c6/managed_training/03-core-rft/03-rft-code-repair)
- [SIX currency-code maintenance](https://www.six-group.com/en/products-services/financial-information/market-reference-data/data-standards.html), HTTP 200 checked 11 December 2026.
- [ISO 20022 catalogue](https://www.iso20022.org/iso-20022-message-definitions), refresh UNVERIFIED: HTTP 403 on 11 December 2026.
""",encoding="utf-8")
    return manifest


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=OUT)
    print(json.dumps(build(parser.parse_args().output),indent=2))
