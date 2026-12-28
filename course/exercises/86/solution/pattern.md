# Pattern: supplier contract terms into a catalogue

## Problem

A team types the terms of supplier contracts into a catalogue by hand, slowly, and the costly mistakes are in the terms that are hardest to read: release periods or cut-offs, cancellation terms, and prices per person or by age.

## Context

Contracts arrive as documents in many shapes, a few hundred a season, and the catalogue prices what customers are quoted. A price may be per unit, per person or per age band, and each supplier draws its bands its own way. The people who type them know which terms cost money, and a sponsor who asks for speed may not.

## Design

A model reads each contract into a strict shape that holds every way the customer prices, age bands included; every value it cannot read is left empty and flagged; rules in code check the season, the currency, the rate basis and that bands meet exactly; code works out a party's price; a person approves every row; a signed golden set gates every change.

## Traps

- T1: Building what the sponsor's sentence asks for instead of what the team needs [F4]
- T2: Letting the model guess a term the contract does not state, such as a release period [F1, F5]
- T3: Reading a rate per person as the rate for a room, or a child's price as an adult's [F2, X2]
- T4: Accepting numeric dates that read both ways, day first or month first [F3]
- T5: Counting a launch as success when people try the tool once and never come back [F6]
- T6: Assuming one price per unit or per person, when suppliers draw age bands their own way [X1, X5]
- T7: Pricing a party without checking that every age falls in a band, and that the bands meet exactly [X3, X4]

## Evidence

- The first prototype scored 100% on the request and 17% on the team's needs [F4].
- A single guessed release period blocked a build at 9 of 10, because that case was critical [F5].
- The biggest drop in adoption came after the first try, so the first week, and the first return, matter most [F6].
- The shadow week found a missing runbook step while the engineer could still help [F7].
- At the second customer, every supplier drew its age bands differently, and the reading had to change shape [X1, X5].
- Overlapping bands from one reply blocked a critical case, as a guessed release period did at the first [X3, F5].

## Template

Start from the starter kit, which holds the starter of each document the team writes: discovery-brief.md, scope-of-work.md, eval-spec.json, demo-script.md and handover/README.md, each with its headings and checks. Change the reading's shape to the customer's prices before the golden set is agreed.

## Review

Reviewed by: practice lead
