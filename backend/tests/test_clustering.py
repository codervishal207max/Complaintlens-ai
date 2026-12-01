import pandas as pd

from app.ml.clustering.complaint_clusterer import cluster_id, find_clusters
from app.ml.pipeline import prepare_frame
from tests.helpers import demo


def test_clusters_are_found_and_homogeneous():
    df, _, X = demo()
    d = prepare_frame(df)
    cl = find_clusters(d, X, min_cluster_size=5)
    assert 10 <= len(cl) <= 40
    for c in cl:
        g = d.loc[c["positions"]]
        assert len(g) >= 5
        assert g["category"].nunique() == 1 and g["ward"].nunique() == 1 and g["district"].nunique() == 1


def test_cluster_ids_are_stable():
    assert cluster_id("MP", "Bhopal", "Ward 3", "drainage") == cluster_id("MP", "Bhopal", "Ward 3", "drainage")
    assert cluster_id("MP", "Bhopal", "Ward 3", "drainage") != cluster_id("MP", "Bhopal", "Ward 4", "drainage")
    assert cluster_id("MP", "Bhopal", "Ward 3", "drainage") != cluster_id("UP", "Bhopal", "Ward 3", "drainage")


def test_small_groups_not_clustered():
    df, _, X = demo()
    d = prepare_frame(df).iloc[:30].reset_index(drop=True)
    assert find_clusters(d, X[:30], min_cluster_size=50) == []
