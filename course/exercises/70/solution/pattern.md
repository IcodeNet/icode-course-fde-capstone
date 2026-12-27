# Pattern: supplier contract terms into a catalogue

## Problem

A team types the terms of supplier contracts into a catalogue by hand, slowly, and the costly mistakes are in the terms that are hardest to read: release periods, cancellation terms and rates per person.

## Context

Contracts arrive as documents in many shapes, a few hundred a season, and the catalogue prices what customers are quoted. The people who type them know which terms cost money, and a sponsor who asks for speed may not.

## Design

A model reads each contract into a strict shape; every value it cannot read is left empty and flagged; rules in code check the season, the currency and the rate basis; a person approves every row before the catalogue; a signed golden set gates every change.

## Traps

- T1: Building what the sponsor's sentence asks for instead of what the team needs [F4]
- T2: Letting the model guess a term the contract does not state, such as a release period [F1, F5]
- T3: Reading a rate per person as the rate for a room [F2]
- T4: Accepting numeric dates that read both ways, day first or month first [F3]
- T5: Counting a launch as success when people try the tool once and never come back [F6]

## Evidence

- The first prototype scored 100% on the request and 17% on the team's needs [F4].
- A single guessed release period blocked a build at 9 of 10, because that case was critical [F5].
- The biggest drop in adoption came after the first try, so the first week, and the first return, matter most [F6].
- The shadow week found a missing runbook step while the engineer could still help [F7].

## Template

Start from the starter kit, which holds the starter of each document the team writes: discovery-brief.md, scope-of-work.md, eval-spec.json, demo-script.md and handover/README.md, each with its headings and checks.

## Review

Reviewed by: practice lead
