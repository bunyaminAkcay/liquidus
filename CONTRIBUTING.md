# Contributing

Thanks for your interest in liquidus.

## Contributor License Agreement

liquidus is licensed under the Elastic License 2.0. Before a pull request can be merged, you need to
sign the [Contributor License Agreement](CLA.md) once. The CLA bot will ask you to do this on your
first pull request; signing is a single comment.

Why: the CLA lets the maintainer keep offering liquidus under its current license and use
contributions in the hosted service at liquidus.app. You keep the copyright of your contribution.

## Ground rules

- **Model changes need evidence.** A change that alters the model's output must come with the
  validation numbers before and after (`liquidus evaluate`), on both the training coins and the
  unseen coins. Improvements inside the noise band are not accepted.
- **No look-ahead.** The model may only use information available at the time of each bar.
  Real liquidations are a fitting target and a calibration input, never a predictor.
- **Keep v1 reproducible.** `pytest` includes a golden test that pins the v1 simulation output.
  If your change intentionally alters it, it belongs to a new model version, not to v1.
- English everywhere: code, comments, docs, commit messages.

## Development

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev,server]"
ruff check . && pytest -q
```
