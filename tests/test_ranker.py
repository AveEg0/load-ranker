import pandas as pd
import pytest

from load_ranker.ranker import add_rpm, load_and_clean


@pytest.fixture
def sample_df():
    return pd.DataFrame([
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
    ])


def test_load_and_clean(tmp_path):
    path = tmp_path / "load.csv"
    path.write_text("load_id,origin,dest,equipment,rate,miles,deadhead\n"
                 "L1,A,B,van,1000,500,50\n")
    df, _ = load_and_clean(path)
    assert df.loc[df["load_id"] == "L1", "rate"].iloc[0] == 1000


def test_load_and_clean_skips_garbage_rate(tmp_path):
    p = tmp_path / "loads.csv"
    p.write_text(
        "load_id,origin,dest,equipment,rate,miles,deadhead\n"
        "L1,A,B,van,1000,500,50\n"
        "L2,A,B,van,CALL,500,50\n"
    )
    df, skipped = load_and_clean(p)
    assert len(df) == 1 and skipped == 1


def test_load_and_clean_skips_zero_miles(tmp_path):
    p = tmp_path / "loads.csv"
    p.write_text(
        "load_id,origin,dest,equipment,rate,miles,deadhead\n"
        "L1,A,B,van,1000,500,50\n"
        "L2,A,B,van,1000,0,50\n"
    )
    df, skipped = load_and_clean(p)
    assert len(df) == 1 and skipped == 1


def test_load_and_clean_skips_empty_str_key(tmp_path):
    p = tmp_path / "loads.csv"
    p.write_text(
        "load_id,origin,dest,equipment,rate,miles,deadhead\n"
        "L1,A,B,van,1000,500,50\n"
        "L2,A,B,van,,500,50\n"
    )
    df, skipped = load_and_clean(p)
    assert len(df) == 1 and skipped == 1


def test_add_rpm(sample_df):
    df = add_rpm(sample_df)
    assert df.loc[df["load_id"] == "L1", "true_rpm"].iloc[0] == pytest.approx(1.82)
