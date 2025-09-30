# AutoTestAI Playground (mini-project)

A tiny, **hands-on** project to understand how these tools work **together**:

- ✅ `pytest` (unit + integration tests)
- ✅ `pytest-cov` / `coverage.py` (coverage)
- ✅ `hypothesis` (property-based tests)
- ✅ `mutmut` (mutation testing)
- ✅ `allure-pytest` (nice HTML reports)
- ✅ simple **test prioritization** script (orders tests from a CSV history)

---

## 🚀 Quickstart

```bash
# 1) Create venv and install deps
python -m venv .venv
# Windows: .venv\Scripts\activate   |  Linux/macOS: source .venv/bin/activate
pip install -U pip
pip install -e .

# 2) Run tests with coverage + Allure results
pytest

# 3) View coverage
coverage html  # opens ./htmlcov/index.html
# or just read the terminal summary already printed by pytest-cov

# 4) Mutation testing (local)
mutmut run --paths-to-mutate src/autotestai_playground --tests-dir tests --runner "pytest -q"
mutmut results

# 5) Allure report (requires allure CLI installed separately)
#   Install: https://docs.qameta.io/allure/#_installing_a_commandline
#   Then:
allure serve reports/allure-results
```

---

## 🧩 What you're testing

A small `Account` class (uses `Decimal`) with `deposit`, `withdraw`, and `transfer`.

- Unit tests: happy paths + error handling
- Property-based tests (Hypothesis): invariants like **no negative balances**, **rounding to cents**
- Integration test: `transfer` between two accounts

---

## 🧪 Test Prioritization (toy example)

The script at `tools/prioritize.py` reads a small CSV (`tools/test_history.csv`) and orders test files by:

- failure rate (recent failures first)
- then by duration (longer tests later by default, but you can flip the logic)

```bash
# Update history after a run (junit XML produced by pytest addopts)
pytest --junitxml=reports/pytest-junit.xml --durations=0

# Rebuild history CSV (append/merge simple stats)
python tools/prioritize.py --update-from reports/pytest-junit.xml

# Get suggested order
python tools/prioritize.py --suggest
# Then run the prioritized subset
pytest -k "$(python tools/prioritize.py --regex)" -q
```

> This is intentionally **simple** so you can read the code. Later, you can swap in a small ML model.

---

## 🛠️ Repo layout

```text
autotestai-playground/
├─ src/autotestai_playground/
│  ├─ __init__.py
│  └─ account.py
├─ tests/
│  ├─ test_account_unit.py
│  ├─ test_account_property.py
│  └─ test_integration.py
├─ tools/
│  ├─ prioritize.py
│  └─ test_history.csv
├─ reports/               # pytest/junit & allure results will land here
├─ .github/workflows/ci.yml
├─ pyproject.toml
├─ pytest.ini
├─ .coveragerc
├─ mutmut.ini
└─ README.md
```

---

## 💡 Tips

- Break tests into **unit**, **property**, and **integration** so you see each tool’s value.
- After you change the code (e.g., comment out a validation), run:
  - `pytest` → some tests should fail
  - `mutmut run` → watch mutants survive/ die
  - check **coverage** and **Allure** to explore failures and steps.
- When comfortable, try adding a **new invariant** and write the corresponding property test.
```