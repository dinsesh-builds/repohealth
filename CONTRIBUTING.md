# Contributing

Issues and patches are welcome.

## If a check looks wrong

Tell me the repo, the score you got and which check you expected to pass. Public repos only. Do not send tokens.

## Working on it

```bash
python -m venv .venv
pip install -e .
python -m unittest discover -s tests
```

## One rule

Keep the checks based on facts from the API. If a check needs a guess, leave it out.
