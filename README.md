# Poll State Contract

A dependency-free, offline regression check for job adapters that expose `poll()`.
Keep the expected backend result independent of the adapter's observed result.
Check both state and exit code before a downstream job treats a dependency as successful.

```sh
python poll_state_contract.py expected.json legacy-example.json
python -B -m unittest -v
```

A comparison uses two JSON objects keyed by fixture name. Each value has a normalized
`state` and an explicit integer or null `exit_code`. Capture **actual** from your public
polling API with a synthetic backend response; don't use the same formatter/parser
to produce both inputs. Extra fields like collection path, metrics and messages do not
affect the result. The tool never submits a job or parses prose for status.

Example cases from the symptom in [runplz #387](https://github.com/pirl-unc/runplz/issues/387):
a failure with exit 137 under a directory named `completed`, a pending job under
`error-free`, and a failure under a neutral path. The checked-in observations are
handwritten examples matching the reported outcomes, not captured runplz output.
A successful job is included as a control.

Exit 0: exact match; 1: missing, extra, or different result; 2: malformed input.
This checks local fixture output only, not the behavior of a cloud backend.
