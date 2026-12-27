# Demo script: acme-travel supplier contract and rate extractor

## Outcome

Time: 3 min

- We agreed with the contracts lead what correct means: the costly fields read right on the signed golden set, at a pass mark of 90%, and a block on any critical case.
- Today build v0.4 passes 10 of 10 cases, and the contracts lead accepted it on its gate report.

## Live case

Time: 7 min

- acme-ct-112, a studio contract that arrived on Monday, read live from the PDF the supplier sent (chosen by: contracts lead).
- Its row goes to the review queue, and the contracts lead approves it on screen.

## Failure on purpose

Time: 4 min

- acme-ct-117 states no release period, so a guess would cost money.
- The build leaves the release period empty and flags it, and the row waits at the top of the review queue.
- The contracts assistant asks the supplier, as today, and the row reaches the catalogue only after that.

## Adoption

Time: 4 min

- Six intended users: five contracts assistants and the contracts lead.
- We report how many tried it, how many came back in a second week, and how many relied on it this week by accepting rows unchanged.

## Decision

Time: 2 min

- Will the sponsor roll the extractor out to the whole contracts team for the summer season?
