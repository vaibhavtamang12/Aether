from spark.transformations.cleaning import deduplicate, validate_and_quarantine


def test_latest_record_wins():
    rows = [{"id":"A", "updated_at":"2026-01-01"}, {"id":"A", "updated_at":"2026-01-02"}, {"id":"B", "updated_at":"2026-01-01"}]
    assert len(deduplicate(rows, "id")) == 2
    assert next(row for row in deduplicate(rows, "id") if row["id"] == "A")["updated_at"] == "2026-01-02"

def test_invalid_rows_are_quarantined():
    good, bad = validate_and_quarantine([{"id":"A", "email":"a"}, {"id":"B", "email":None}], ["id", "email"], "customers")
    assert len(good) == 1 and len(bad) == 1 and "missing_required" in bad[0]["failure_reason"]
