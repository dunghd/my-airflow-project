# My Airflow project — local run instructions

This repository contains a small example DAG at:

```text
src/my_airflow_project/dags/simple_pipeline_dag.py
```

These instructions assume you are using Apache Airflow 3.1.0 and running Airflow locally via the project's Poetry virtual environment (see `pyproject.toml`). All commands below use `poetry run ...` where appropriate. If you run Airflow in a different environment (system service, container, etc.) adapt the env vars or symlink steps accordingly.

## Make Airflow discover the DAG (options)

1. Set Airflow's dags_folder to your package DAGs directory (recommended for local dev)

This tells Airflow where to look for DAG files. Run these in the shell/terminal where you will start Airflow:

```zsh
# Point Airflow to the project's DAGs folder for this session
export AIRFLOW__CORE__DAGS_FOLDER="/Users/dung.ho/Documents/Training/Airflow/my-airflow-project/src/my_airflow_project/dags"

# Make sure the package src/ directory is on PYTHONPATH so imports within package work
export PYTHONPATH="/Users/dung.ho/Documents/Training/Airflow/my-airflow-project/src:$PYTHONPATH"

# Start scheduler and webserver (use separate terminals or background jobs)
poetry run airflow scheduler &
poetry run airflow webserver
```

Notes for Airflow 3.1.0: `core.dags_folder` is still the configuration key; setting the env var `AIRFLOW__CORE__DAGS_FOLDER` is supported and documented in the Airflow CLI & environment variables reference.

1. Symlink the DAG into Airflow's active dags folder

If you don't want to change config, symlink the file into the Airflow `dags/` folder visible to the service:

```zsh
# Default AIRFLOW_HOME is $HOME/airflow if not set
mkdir -p "${AIRFLOW_HOME:-$HOME/airflow}/dags"
ln -s "/Users/dung.ho/Documents/Training/Airflow/my-airflow-project/src/my_airflow_project/dags/simple_pipeline_dag.py" \
  "${AIRFLOW_HOME:-$HOME/airflow}/dags/simple_pipeline_dag.py"

# restart to re-parse
poetry run airflow scheduler &
poetry run airflow webserver
```

1. Install your package into the same Python environment Airflow uses (recommended for package-based projects)

If your DAG imports modules from the `my_airflow_project` package, install the package into the env where Airflow runs:

```zsh
# install dependencies and the package in the poetry venv
poetry install

# verify import works in that venv
poetry run python -c "from my_airflow_project.dags.simple_pipeline_dag import dag; print('OK', dag.dag_id)"
```

1. Create a small bridge file in the configured Airflow dags folder

If the package is installed (or PYTHONPATH is set) but your DAG file is located elsewhere, add a tiny file that imports and exposes the DAG object. Save the bridge in `$AIRFLOW_HOME/dags`:

```python
# simple_pipeline_bridge.py
from my_airflow_project.dags.simple_pipeline_dag import dag as dag
```

Create it from the shell:

```zsh
cat > "${AIRFLOW_HOME:-$HOME/airflow}/dags/simple_pipeline_bridge.py" <<'PY'
from my_airflow_project.dags.simple_pipeline_dag import dag as dag
PY

# restart scheduler/webserver after adding the file
poetry run airflow scheduler &
poetry run airflow webserver
```

## Verification commands

List DAGs known to Airflow:

```zsh
poetry run airflow dags list
```

List tasks in the DAG (should show start/process/end):

```zsh
poetry run airflow tasks list simple_pipeline
```

If Airflow fails to parse the DAG, check scheduler/webserver logs (they include DAG parse errors). You can also validate importability directly:

```zsh
poetry run python -c "from my_airflow_project.dags.simple_pipeline_dag import dag; print('Loaded', dag.dag_id)"
```

## Troubleshooting notes

- If you run Airflow as a service (systemd/launchd/container), environment variables set in an interactive shell won't apply. Update the service configuration or use the symlink/bridge file approach.
- If you see ImportError for `airflow` when importing the DAG file from Python, make sure `poetry install` succeeded and you run Airflow from that venv.
- Allow ~30–60 seconds after starting the scheduler/webserver for DAGs to be parsed and appear in the UI.

## CI / automated checks

You already have `tests/test_simple_pipeline_dag.py` which asserts the DAG module is importable and exposes tasks. Run it with:

```zsh
poetry run pytest -q
```

## Completion

If you want, I can:

- Create the bridge file in your Airflow `dags/` folder (I can add it to the repo or create it under AIRFLOW_HOME), or
- Add a dedicated `dzun-local/Running-Scripts.md` section with the exact commands you use locally, or
- Help update your system/service configuration for Airflow to set `AIRFLOW__CORE__DAGS_FOLDER` permanently.
