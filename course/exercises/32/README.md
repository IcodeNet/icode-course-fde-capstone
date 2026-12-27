# The golden set and the specification the customer signs

## Concept

Step 3.1 leaves criteria a test can measure: kinds, fields, critical or not. A criterion still needs something to measure against. "Every release period matches the agreed reading" means nothing until someone has agreed the reading of real contracts, including the awkward ones. This step builds the **golden set**, the contracts with their agreed readings, and the **evaluation specification** around it, which the contracts lead signs. From then on, "is it working?" has one answer.

## Theory

**The golden set.** `eval-spec.json` holds 30 invented contracts of the kinds acme-travel receives. For each, the contracts team agrees the **reading**: the value of each of the six fields, or empty where the contract does not state it, as in [step 0.2](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/02/README.md). Each case lists the **traps** it holds, from [step 1.3's profile](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/14/README.md): no currency, a rate per person, numeric dates, no release period, no cancellation terms, cancellation terms in a sentence. A case with no trap is **clean**.

**Coverage.** The traps are the contracts team's own labels: the code checks them against the agreed readings, not against the contract's text, so a rate per person or a date written in numbers is taken on the team's word. Every trap needs at least two cases, so a build cannot pass a trap by luck on one contract, and at least two clean cases keep the easy contracts honest too. The given draft has only one contract with no cancellation terms: the code says so, and the team adds another before signing.

**Readings agree with traps.** A case marked "no release period" has an empty agreed release period, and a case with an empty agreed release period is marked as such. The same holds for the currency and the cancellation terms. A case of cancellation terms in a sentence has its terms stated, so its agreed cancellation is filled in; it cannot also be a case of no cancellation terms, and a trap is listed once. A disagreement is a typing slip in the golden set, and a golden set with slips in it scores the build against the wrong answers. acme-gs-08 is one: it is marked "no release period", yet someone typed a release period of 14 days into its agreed reading, probably from the contract above it.

**Critical cases.** A critical case is one that must pass, every time, whatever the average (step 3.1). Here a critical case holds a trap for a costly field: no release period, no cancellation terms, or cancellation terms in a sentence. There are at least three. acme-gs-03 is marked critical and holds none of those traps, so it is either the wrong case or marked by mistake.

**The pass mark and the sign-off.** The **pass mark** is the share of cases a build must pass, above a half and at most 1: here 95%. The specification has a version and the date it was prepared, and the contracts lead signs it, on a date: no date is later than today, the day of the engagement (`TODAY`), and the signature is not older than the draft it signs. The given draft is not signed yet: their team lives with the result (step 1.4), so they agree what a correct reading is. From the signature on, the specification is the contract between the engagement and the customer: Module 4's build is judged by it, and a change to it needs a new version and a new signature, as with the scope in [step 2.3](https://github.com/IcodeNet/icode-course-fde-capstone/blob/main/course/exercises/24/README.md).

**What the code checks, and what it cannot.** The code checks coverage, consistency, critical cases, the pass mark and the sign-off. Whether each agreed reading is right is the contracts team's judgement: that is why they agree it, and why the golden set is theirs, not the engineer's.

## Check questions

```question
id: two-cases
prompt: Why does every trap need at least two cases in the golden set?
options:
  - So that the golden set is longer
  - So that a build cannot pass a trap by luck on a single contract
  - Because the pass mark is 95%
answer: So that a build cannot pass a trap by luck on a single contract
explanation: >-
  One contract with a rate per person can be read right by accident, for example because its rate happens to look
  like a room rate. Two contracts written differently make luck much less likely to pass.
```

```question
id: inconsistent
prompt: A case is marked "no release period", and its agreed reading has a release period of 14 days. What should happen?
options:
  - Nothing, because the reading wins
  - The golden set is fixed before it is signed, because a reading that disagrees with its own trap scores the build against a wrong answer
answer: The golden set is fixed before it is signed, because a reading that disagrees with its own trap scores the build against a wrong answer
explanation: >-
  If the contract has no release period, a build that leaves it empty and flags it is right, and this case would call
  it wrong. Slips like this are why the specification is checked before anyone signs it.
```

```question
id: who-signs
prompt: Who signs the evaluation specification at acme-travel, and why?
options:
  - The sponsor, because the sponsor pays
  - The contracts lead, because their team lives with the result and knows what a correct reading of a contract is
  - The engineer, because the engineer wrote it
answer: The contracts lead, because their team lives with the result and knows what a correct reading of a contract is
explanation: >-
  The sponsor signs what is built and paid for (the scope); the contracts lead signs what correct means. An engineer
  who signs their own specification is marking their own homework.
```

```question
id: why-sign
prompt: In your own words, what changes once the contracts lead has signed the specification?
answer: >-
  Whether the build works stops being a matter of opinion: it is the score on the signed golden set, with every
  critical case passing and the pass mark met. Any change to the cases or the pass mark makes a new version that needs
  a new signature.
explanation: >-
  This is the step 0.2 problem solved: one number counts, and everyone agreed which one before the build began.
```

## Hands-on

`main.py` holds `TRAPS`, `MIN_PER_TRAP`, `MIN_CLEAN`, `COSTLY_TRAPS`, `MIN_CRITICAL`, `EMPTY_WHEN`, `SIGNER`, the `Reading`, `Case` and `Spec` models, and `load`. Write two functions, and read `test_main.py` first:

- `trap_coverage(spec)`: how many cases hold each trap, every trap in order, zero included, then the clean cases.
- `spec_problems(spec)`: every problem, case by case, then the specification as a whole, in the order and wording of the docstring.

Press **Run tests**. Then run it, in a second terminal in the `course` folder:

```sh
source .venv/bin/activate
cd .workshop/tracks/python/playgrounds/32   # this step's folder: 32 is step 3.2
python main.py
```

It prints the coverage of each trap (one case with no cancellation terms, six clean), then five problems: acme-gs-03 marked critical with no costly trap, acme-gs-08's release period, the id acme-gs-29 used twice, too few cases with no cancellation terms, and no signature yet.

## Recap and next

The golden set is the customer's own answers to real kinds of contract; the specification adds coverage, critical cases, a pass mark and a signature. **Next:** step 3.3 scores a build against it, and blocks the build that fails a critical case, however good its average.
