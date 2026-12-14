# Flight duty planner

A dependency-free Python planner for the Polaris Aviation backend assignment. It evaluates supplied duties, selects the best non-overlapping set within the crew limit, replans after cumulative timetable updates, and independently validates each generated result.

## Run the planner

```bash
python main.py "Example input.json"
```

The command prints a JSON object containing the base plan and one plan per update. Invalid JSON or input is reported to standard error with a non-zero exit code.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Configuration and design

Business constraints live in [core/constants.py](./core/constants.py). The implementation uses exhaustive candidate enumeration, which is easy to verify and efficient for the assignment's small input bounds. Candidate plans are ranked by maximum covered legs, fewer crews, minimum total connection wait, then lexicographically sorted duty IDs for deterministic output.

The implementation is split by responsibility: [core/input_validation.py](./core/input_validation.py) parses and validates input, [core/duty_evaluator.py](./core/duty_evaluator.py) checks proposed duty legality, [core/optimizer.py](./core/optimizer.py) chooses the best assignments, [core/plan_validator.py](./core/plan_validator.py) independently validates plan feasibility and reporting, and [core/planner_service.py](./core/planner_service.py) applies cumulative updates and orchestrates planning. [planner.py](./planner.py) remains a small compatibility facade for imports. Code comments and docstrings have been omitted as requested.

## Candidate's written response

Create `DECISIONS.md` yourself. The assignment requests that its three answers be written in your own words and not drafted or rewritten by AI.
