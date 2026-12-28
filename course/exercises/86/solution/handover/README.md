# Handover: acme-excursions excursion supplier contracts

## What it does

- Reads each supplier contract that arrives in the contracts mailbox and proposes its price list row: every age band with its ages and price, the currency, the cut-off and the cancellation terms.
- Leaves every value the contract does not state empty and flags it, refuses bands that overlap or leave a gap, and works out a party's price in code; a person approves every row.
- Is accepted on the signed specification, [evals/eval-spec.json](evals/eval-spec.json), version 1, signed by the contracts lead.

## Who owns it

- Owner: IT lead, who runs the service and answers its alerts
- The contracts lead owns what a correct reading is, and signs each new version of the specification
- The data protection officer approves any change to where contract text goes

## How to run it

- The service runs on acme-excursions' own server, started and stopped by the IT lead as any other internal service.
- The review screen is the contracts team's; every row waits there for a person.
- After any change to a prompt, a model or a rule, the gate of step 8.3 runs over evals/eval-spec.json, and must pass.
