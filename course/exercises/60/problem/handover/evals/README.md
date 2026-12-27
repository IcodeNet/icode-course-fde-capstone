# The evals

The signed specification, `eval-spec.json`, holds ten agreed readings of real contracts and a pass mark of 90%. Run it after any change to a prompt, a model or a rule, from the service's folder. The command runs step 4.5's gate over this specification: the gate's test, `evals/test_gate.py`, is in the service's repository beside the code, not in this pack.

```sh
python -m pytest evals
```

A build that misses the pass mark, or gets any critical case wrong, is blocked. A change to the specification itself is a new version, signed again by the contracts lead.
