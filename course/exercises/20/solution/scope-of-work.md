# Scope of work: acme-travel supplier contract and rate extractor

## Goal
- Cut the hand typing of supplier contracts, and the costly mistakes in release periods and per-person rates, for the contracts team.

## In scope
- S1: Read each supplier contract from the contracts mailbox and propose its six catalogue fields [N7, N8].
- S2: Leave empty and flag for a person every field a contract does not state, and never guess one [N4, N9].
- S3: Read a rate per person as a room rate only when the contract states the occupancy [N6].
- S4: Propose the release period once, for both the catalogue and the allocation tracker [N3, N4, N12].
- S5: Show the contracts team every proposed row, and add nothing to the catalogue until a person approves it [N3].

## Out of scope
- O1: Writing to the booking system, which only the nightly export does today [N16].
- O2: Chasing suppliers for missing terms, which stays with the contracts assistants.
- O3: Pricing holidays, which the itinerary builder does from the catalogue.

## Assumptions
- A1: Contract text may go to a model provider in the UK or the EU under a data processing agreement (confirmed by: data protection officer).
- A2: A service account can read the contracts mailbox without a person's password (confirmed by: IT lead).
- A3: A contracts assistant checks every proposed row before it enters the catalogue (confirmed by: contracts lead).
