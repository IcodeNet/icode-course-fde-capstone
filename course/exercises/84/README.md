# The build, adapted

## Concept

Step 8.2 leaves a signed specification for contracts priced by age band. The thin build of [Module 4](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/40/README.md) reads one nightly rate. Here a contract has a price for each age band, and a family's price depends on everyone's age. This step adapts the strict reading to bands, works out a party's price in code, and runs the build through the gate over the JSON each recorded reply holds, one for each case of the golden set.

## Theory

**Bands, read strictly.** As in [step 4.1](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/40/README.md), a reply is data from outside, and anything that does not fit is left empty and flagged. A list of bands fits when each has exactly from_age, to_age and price, the ages are whole numbers, only the last band may be open-ended (to_age null), the price is text read as `Decimal` (0 allowed: a child may go free), and the bands come in age order and meet exactly, with no gap and no overlap. A reply whose bands overlap, as one of the given replies' do, is flagged rather than guessed at.

**What `recorded.json` holds.** Each entry is the JSON object a recorded reply holds: the reading the model returned, without the message around it. There is no message envelope, no synthetic `msg_acme_…` or `req_acme_…` id, and no client plays it through `httpx2.MockTransport`: [step 4.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/42/README.md) already tests the call, the stop reason and the repair on whole replies, and this step changes only what is read from the JSON.

**A party's price, in code.** "Rules in code, language in the model": the model reads the bands, and `party_price` adds each person's band price. An age in no band (a five-year-old on a dive from age 10) has no price, and the code says so with None instead of a wrong total.

**Every penny of the sum.** `Decimal` works in a **context**: a setting that says how many significant digits (digits from the first one that is not zero) an answer keeps. The default keeps 28 and rounds the rest, without an error. So adding prices that sit far apart loses the small one: 1E+30 (a 1 followed by 30 zeros) plus 0.01 is rounded to 1.000000000000000000000000000E+30, and the penny is gone. No excursion costs that much, but a test can build any band. The given `exact_digits` counts the digits the sum needs: from the highest place any price reaches down to the lowest place any price has, plus one digit for each ten-fold of the party's size, because twelve prices can add up to twelve times the largest. `party_price` adds the prices in its own context with that many digits (`decimal.localcontext()`).

**The gate, short.** The given `gate` is [step 3.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/34/README.md)'s, short: a case passes when every field is as agreed, and an agreed empty field is empty and flagged, never guessed; the share must reach the pass mark, as fractions, and every critical case must pass. The adapted build passes 10 of 10. With the overlapping reply it passes 9 of 10, which meets the pass mark, and is still blocked, because acme-xs-02 is critical. A run that gives two outputs for one case is blocked too ("the run gives acme-xs-02 twice"): otherwise the verdict would depend on which of the two came last, so the same run could pass in one order and fail in another. Only the verdict is fixed: the count of cases passed and the reasons can still change with the order, because the last output for a case is the one scored. This short gate scores only: it does not check the sign-off or the pass mark's range, as step 3.3's full gate does.

**What the code checks, and what it cannot.** The tests check the reading, the price and the gate on the JSON of the given replies. Whether a real model reads bands this well is for a real golden-set run on whole recorded replies of the real model, as in Module 4. The [supplier contract and rate extractor](https://github.com/IcodeNet/icode-travel-supplier-extractor) is the portfolio project this build extends.

## Check questions

```question
id: overlap
prompt: A reply gives bands 0 to 3 and 3 to 11. What does read_bands return, and why?
options:
  - The bands, since both are valid
  - None, because a 3-year-old would be in two bands, so the reading is flagged for a person
answer: None, because a 3-year-old would be in two bands, so the reading is flagged for a person
explanation: >-
  Bands must meet exactly. Choosing one band for the overlap would be a guess, and guesses are what the build never
  makes.
```

```question
id: no-band
prompt: Why does party_price return None for a party with a five-year-old on a dive from age 10?
options:
  - Because the child goes free
  - Because no band covers that age, so there is no price to quote, and a person must decide
answer: Because no band covers that age, so there is no price to quote, and a person must decide
explanation: >-
  A total that silently skipped the child would quote the family too little. None is an honest answer.
```

```question
id: critical
prompt: In your own words, why does 9 of 10 at a pass mark of 90% still block the build?
answer: >-
  Because acme-xs-02, the case that failed, is critical: its age bands are a costly trap, and the gate blocks on any
  critical case, whatever the average.
explanation: >-
  The same rule as acme-travel's guessed release period in step 3.3, for the second customer's costliest trap.
```

## Hands-on

`main.py` holds `FIELDS`, `CURRENCIES`, `MONEY`, the limits (`OLDEST`, 120: ages up to 120; `LONGEST_CUT_OFF`, 60: a cut-off of up to 60 days, the longest a supplier holds seats), the models, `load_spec`, `recorded`, `whole`, `read_money`, `exact_digits`, `case_passes` and `gate`. `eval-spec.json` is step 8.2's signed specification, and `recorded.json` holds the JSON of each recorded reply. Write three functions, and read `test_main.py` first:

- `read_bands(raw)`: the bands, or None.
- `read_output(case_id, raw)`: a reply read strictly, with its empty fields flagged.
- `party_price(bands, ages)`: a party's price, added up exactly, or None.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/84   # this step's folder: 84 is step 8.3
python main.py
```

It prints the gate's result, passed with 10 of 10, and a family's price for acme-xs-02's sunset cruise.

## Recap and next

The build reads bands strictly, prices a party in code, and passes the second customer's gate. **Next:** step 8.4 puts what this engagement taught back into the pattern.
