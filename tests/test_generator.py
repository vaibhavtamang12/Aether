import json
from argparse import Namespace

from scripts.generate_data import generate


def test_generator_is_deterministic(tmp_path):
    args = Namespace(customers=5, products=3, orders=8, events=10, seed=7, output=str(tmp_path / "one"), inject_quality_issues=False)
    generate(args); first = (tmp_path / "one" / "customers.jsonl").read_text()
    args.output = str(tmp_path / "two"); generate(args); assert first == (tmp_path / "two" / "customers.jsonl").read_text()
    assert json.loads((tmp_path / "one" / "generation_manifest.json").read_text())["counts"]["orders"] == 8
