import importlib


def test_simple_pipeline_dag_importable():
    """DAG should import without syntax errors and contain expected tasks."""
    mod = importlib.import_module("my_airflow_project.dags.simple_pipeline_dag")
    assert hasattr(mod, "dag"), "module should define 'dag'"
    dag = getattr(mod, "dag")
    task_ids = {t.task_id for t in dag.tasks}
    assert {"start", "process", "end"}.issubset(task_ids)
