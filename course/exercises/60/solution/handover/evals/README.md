# The evals

The signed specification, `eval-spec.json`, holds ten agreed readings of real contracts and a pass mark of 90%. Run it after any change to a prompt, a model or a rule, from the service's folder:

```sh
python -m pytest evals
```

A build that misses the pass mark, or gets any critical case wrong, is blocked. A change to the specification itself is a new version, signed again by the contracts lead.
