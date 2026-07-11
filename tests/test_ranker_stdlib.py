import pytest

from legacy.ranker_stdlib import add_rpm, filter_min_true_rpm, parse_row, summary


@pytest.fixture
def sample_loads():
    return [
        {
            "load_id": "L1",
            "origin": "A",
            "dest": "B",
            "equipment": "van",
            "rate": 1000,
            "miles": 500,
            "deadhead": 50,
            "rpm": 2.0,
            "true_rpm": 1.82,
        },
        {
            "load_id": "L2",
            "origin": "A",
            "dest": "C",
            "equipment": "van",
            "rate": 200,
            "miles": 150,
            "deadhead": 50,
            "rpm": 1.3,
            "true_rpm": 1.0,
        },
        {
            "load_id": "L3",
            "origin": "B",
            "dest": "C",
            "equipment": "van",
            "rate": 4000,
            "miles": 1500,
            "deadhead": 50,
            "rpm": 2.6,
            "true_rpm": 2.6,
        },
    ]


def test_parse_row():
    row = {
        "load_id": "L1",
        "origin": "A",
        "dest": "B",
        "equipment": "van",
        "rate": "1000",
        "miles": "500",
        "deadhead": "50",
    }
    load = parse_row(row)
    assert load["rate"] == 1000
    assert isinstance(load["rate"], int)


def test_parse_row_garbage_rate():
    row = {
        "load_id": "L1",
        "origin": "A",
        "dest": "B",
        "equipment": "van",
        "rate": "CALL",
        "miles": "500",
        "deadhead": "50",
    }
    assert parse_row(row) is None


def test_parse_row_zero_miles():
    row = {
        "load_id": "L1",
        "origin": "A",
        "dest": "B",
        "equipment": "van",
        "rate": "1000",
        "miles": "0",
        "deadhead": "50",
    }
    assert parse_row(row) is None


def test_parse_row_none_key():
    row = {
        "load_id": "L1",
        "origin": "A",
        "dest": None,
        "equipment": "van",
        "rate": "1000",
        "miles": "500",
        "deadhead": "50",
    }
    assert parse_row(row) is None


def test_parse_row_empty_str_key():
    row = {
        "load_id": "L1",
        "origin": "A",
        "dest": "",
        "equipment": "van",
        "rate": "1000",
        "miles": "500",
        "deadhead": "50",
    }
    assert parse_row(row) is None


def test_parse_row_missing_key():
    row = {
        "load_id": "L1",
        "origin": "A",
        "equipment": "van",
        "rate": "1000",
        "miles": "500",
        "deadhead": "50",
    }
    assert parse_row(row) is None


def test_summary(sample_loads):
    rows_summary = summary(sample_loads)
    assert rows_summary["count"] == 3
    assert rows_summary["avg_true_rpm"] == pytest.approx(1.81)
    assert rows_summary["total_revenue"] == 5200


def test_summary_on_empty_list():
    rows = []
    rows_summary = summary(rows)
    assert rows_summary["count"] == 0
    assert rows_summary["avg_true_rpm"] == 0.0
    assert rows_summary["total_revenue"] == 0


def test_add_rpm():
    rows = [
        {
            "load_id": "L1",
            "origin": "A",
            "dest": "B",
            "equipment": "van",
            "rate": 1000,
            "miles": 500,
            "deadhead": 50,
        }
    ]
    new_rows = add_rpm(rows)
    assert new_rows == [
        {
            "load_id": "L1",
            "origin": "A",
            "dest": "B",
            "equipment": "van",
            "rate": 1000,
            "miles": 500,
            "deadhead": 50,
            "rpm": 2.0,
            "true_rpm": 1.82,
        }
    ]


def test_filter_min_true_rpm(sample_loads):
    filtered = filter_min_true_rpm(sample_loads, 1.5)
    assert [load["load_id"] for load in filtered] == ["L1", "L3"]


def test_filter_min_true_rpm_equal_is_included(sample_loads):
    filtered = filter_min_true_rpm(sample_loads, 1.82)
    assert [load["load_id"] for load in filtered] == ["L1", "L3"]
