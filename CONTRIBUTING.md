# Contributing

- Open a pull request into `main`. Do not push directly once branch protection is available.
- Run `ruff check`, `ruff format --check`, `mypy app`, and `pytest` before requesting review.
- Keep business resources out of this repository. Add them in the generated product repository.
- Record a change to the service boundary, authentication approach, or dependency policy in `platform-docs` as an ADR.
- Never commit `.env` files, tokens, or real connection strings.
- Dependency additions need a reason in the pull request and a passing `pip-audit` run.
