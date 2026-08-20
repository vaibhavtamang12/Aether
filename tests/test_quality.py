from quality.validate import validate_dataset


def test_quality_checks_find_duplicates_and_nulls():
    failures = validate_dataset([{"id":"A", "value":1}, {"id":"A", "value":None}], "x", "id", ["id", "value"])
    assert any(f["rule"] == "unique" for f in failures)
    assert any(f["rule"] == "required" for f in failures)
