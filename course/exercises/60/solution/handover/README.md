# Handover: acme-travel supplier contract and rate extractor

## What it does

- Reads each supplier contract that arrives in the contracts mailbox and proposes its catalogue row: the nightly rate per unit, the currency, the season, the release period and the cancellation terms.
- Leaves every value the contract does not state empty and flags it; a person approves every row before it reaches the catalogue.
- Is accepted on the signed specification, [evals/eval-spec.json](evals/eval-spec.json), version 2, signed by the contracts lead.

## Who owns it

- Owner: service owner, in acme-travel's IT team, who runs the service and answers its alerts
- The contracts lead owns what a correct reading is, and signs each new version of the specification
- The data protection officer approves any change to where contract text goes

## How to run it

- The service runs on acme-travel's own server, started and stopped by the IT team as any other internal service.
- The review screen is the contracts team's; [runbook.md](runbook.md) says what to do when an alert fires.
- [evals/README.md](evals/README.md) runs the evals after any change to a prompt, a model or a rule.
