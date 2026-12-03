import os
from pathlib import Path

import pandas as pd
import pytest

from app.main import REQUIRED_COLUMNS, load, run


pytestmark = pytest.mark.quality


@pytest.fixture(scope="module")
def source():
    return os.environ.get("SOURCE_URL", str(Path(__file__).parents[1] / "data/stations.csv"))


@pytest.fixture(scope="module")
def stations(source):
    return load(source)


@pytest.fixture(scope="module")
def job_output(source, tmp_path_factory):
    parquet = run(source, tmp_path_factory.mktemp("job-output"))
    return pd.read_parquet(parquet)


def test_integration_output_contains_stations(job_output):
    assert not job_output.empty


def test_integration_key_columns_have_no_nulls(stations, job_output):
    assert stations[REQUIRED_COLUMNS].notna().all().all()
    assert job_output[["station_id", "fill_rate", "status"]].notna().all().all()


def test_integration_station_id_is_unique(job_output):
    ids = job_output["station_id"]
    assert ids.is_unique, f"Identifiants en double : {ids[ids.duplicated()].tolist()}"


def test_integration_counts_are_nonnegative(stations, job_output):
    assert (stations[["bikes_available", "docks_available"]] >= 0).all().all()
    assert (job_output["bikes_available"] + job_output["docks_available"] > 0).all()


def test_integration_fill_rate_matches_capacity(job_output):
    bikes = job_output["bikes_available"]
    capacity = bikes + job_output["docks_available"]
    assert job_output["fill_rate"].between(0, 1).all()
    assert job_output["fill_rate"].eq((bikes / capacity).round(2)).all()


def test_integration_status_matches_availability(job_output):
    assert job_output["status"].isin(["ok", "empty", "full"]).all()
    assert job_output["status"].eq("empty").equals(job_output["bikes_available"].eq(0))
    assert job_output["status"].eq("full").equals(job_output["docks_available"].eq(0))
