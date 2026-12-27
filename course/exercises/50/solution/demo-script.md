# Demo script: acme-travel supplier contract and rate extractor

## Outcome

Time: 3 min

- The contracts lead signed what correct means: the costly fields read right, at a pass mark of 90%, and a block on any critical case.
- Today build v0.4 passes 10 of 10 cases of the signed extract, ten cases of the golden set, and the contracts lead accepted it on its gate report.
- Before the roll-out, the same gate runs on the whole signed golden set.

## Live case

Time: 7 min

- acme-ct-114, a hotel contract that arrived on Monday, read live from the PDF the supplier sent (chosen by: contracts lead).
- Its row goes to the review queue, and the contracts lead approves it on screen.

## Failure on purpose

Time: 4 min

- acme-ct-117 states no release period, so a guess would cost money.
- The build leaves the release period empty and flags it, and the row waits at the top of the review queue.
- The contracts assistant asks the supplier, as today, and the row reaches the catalogue only after that.

## Adoption

Time: 4 min

- Six intended users: five contracts assistants and the contracts lead.
- After three weeks, 5 tried it, 2 came back in a second week, and 2 relied on it this week by accepting rows unchanged.
- The biggest drop is from tried to came back, so this week we ask the three who left what stopped them, before changing the model.

## Decision

Time: 2 min

- Will the sponsor roll the extractor out to the whole contracts team for the summer season?
