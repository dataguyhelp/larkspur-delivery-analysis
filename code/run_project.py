"""One command rebuilds the whole project: cleaning, analysis outputs and charts.

From the project folder:   python code/run_project.py
"""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent

runpy.run_path(str(HERE / "run_steps.py"))
runpy.run_path(str(HERE / "make_charts.py"))
print("Done. See the outputs and charts folders.")
