import numpy as np
import pandas as pd
import pytest

import common
from conftest import CATEGORIES, FEATURES, NUMBERS, labels


def test_prep01_labels_and_feature_exclusion(dataset):
    assert common.make_target(dataset).tolist() == labels(dataset).tolist()
    features = common.get_features(dataset)
    assert list(features) == FEATURES
    changed = dataset.assign(id_student=0, code_presentation="X", final_result="Fail", date_unregistration=1)
    pd.testing.assert_frame_equal(features, common.get_features(changed))
    with pytest.raises(ValueError, match="final_result"):
        common.make_target(changed.assign(final_result="Other"))


def test_prep02_train_only_transform_and_unknowns(splits):
    train, test = splits[80]
    x = common.get_features(train)
    x.loc[x.index[0], ["region", "active_days"]] = np.nan
    transformer = common.build_pipeline("dt")["preprocessor"].fit(x)
    names = list(transformer.get_feature_names_out())
    assert len(names) == 56 and "region_Unknown" in names  # added a missing region
    assert names[-12:] == NUMBERS
    cat = transformer.named_transformers_["cat"]
    assert cat["onehot"].handle_unknown == "ignore"
    num = transformer.named_transformers_["num"]
    medians = x[NUMBERS].median()
    np.testing.assert_allclose(num["imputer"].statistics_, medians)
    values = x[NUMBERS].fillna(medians)
    np.testing.assert_allclose(num["scaler"].mean_, values.mean())
    np.testing.assert_allclose(num["scaler"].var_, values.var(ddof=0))
    sample = common.get_features(test.head(2))
    sample["region"] = [np.nan, "new region"]
    sample.loc[0, "active_days"] = np.nan
    transformed = transformer.transform(sample)
    assert transformed.shape == (2, len(names)) and np.isfinite(transformed).all()
    assert transformed[0, names.index("region_Unknown")] == 1
    assert transformed[1, [i for i, n in enumerate(names) if n.startswith("region_")]].sum() == 0
    assert transformed[0, names.index("active_days")] == pytest.approx(
        (medians.active_days-values.active_days.mean())/values.active_days.std(ddof=0))
    assert (transformed[:, :-12].sum(axis=1) == [len(CATEGORIES), len(CATEGORIES)-1]).all()
