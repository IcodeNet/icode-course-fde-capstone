# Runbook

Each alert the service raises, who answers it, and what to do, in order.

## model-refused

Owner: service owner

1. Open the contract in the review queue; it waits at the top, marked for a person.
2. Check that the file is a supplier contract: a refusal on anything else, such as a CV sent by mistake, is right.
3. If it is a contract, the contracts assistant types it by hand, and you add it to the next eval review with the contracts lead.

## reply-cut-off

Owner: service owner

1. Check the contract's length: a contract much longer than usual is the common cause.
2. Leave the row with the contracts team, who type it by hand as before.
3. If cut-off replies come more than once a week, raise the reply's token limit, then run the evals before the change goes live.

## model-service-error

Owner: service owner

1. Read the status code in the alert: 429 or 529 means the provider is busy, other codes mean a request it refused.
2. For 429 or 529, wait: the contracts arrive again on the next run, and nothing is lost.
3. For any other code, open a ticket with the provider and tell the contracts lead that rows will wait.

## model-unreachable

Owner: IT lead

1. Check acme-travel's own network and its proxy first.
2. Check the provider's status page.
3. Tell the contracts lead how long rows will wait; the team types urgent contracts by hand.

## load-refused

Owner: contracts lead

1. Read the reasons in the alert: each names a row and what is wrong with it.
2. Fix each row in the review screen, or remove it from the batch.
3. Load the batch again; a load is safe to repeat.

## gate-blocked

Owner: service owner

1. Do not release the build: the version in service stays in service.
2. Read the gate report's reasons, and send each case that failed to whoever changed the prompt, the model or the rule.
3. Release only a build whose gate report passes.

## review-queue-old

Owner: contracts lead

1. Open the review queue, oldest row first.
2. Share the rows out across the contracts team for the day.
3. If the queue stays old for a week, raise it with the sponsor: the team needs time for reviews.
