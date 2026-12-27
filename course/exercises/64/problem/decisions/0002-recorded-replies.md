# Recorded replies in the tests, one repair at most

Status: accepted

## Chosen

The tests play the model with replies recorded in the API's exact shape, and the service asks the model again at most once, when a reply is not JSON.

## Why

Tests on recorded replies are free, offline and give the same answer every time, so they run on every change; a second repair rarely fixes what the first did not, and doubles the cost.

## Given up

The tests do not show how a new model reads contracts; the golden set does that, and a contract whose reply fails twice waits for a person.
