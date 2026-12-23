"""Build a portable HTML report with aggregate JSON and no server dependencies."""
import argparse
import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from .model import analyze


def build(source, output):
    data = analyze(source)
    output.mkdir(parents=True, exist_ok=True)
    env = Environment(loader=FileSystemLoader(Path(__file__).parent), autoescape=True)
    page = env.get_template("dashboard.html").render(**data)
    (output/"index.html").write_text(page, encoding="utf-8")
    (output/"metrics.json").write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="HR_Analytics.csv")
    parser.add_argument("--output", type=Path, default=Path("report"))
    args = parser.parse_args()
    build(args.source, args.output)
