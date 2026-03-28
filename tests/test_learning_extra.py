import pytest

from services.learning.labeler import label_outcome
from services.learning.updater import PolicySnapshot, bump_policy


def test_label_outcome_bad_when_hit_sl_only():
    label, error = label_outcome(hit_tp=False, hit_sl=True, mfe=2.0, mae=0.5)
    assert label == "bad"
    assert error == "stop_loss"


def test_label_outcome_ambiguous_when_hit_tp_and_hit_sl():
    label, error = label_outcome(hit_tp=True, hit_sl=True, mfe=2.0, mae=0.5)
    assert label == "ambiguous"
    assert error == "mixed"


def test_label_outcome_bad_when_mae_exceeds_mfe():
    label, error = label_outcome(hit_tp=False, hit_sl=False, mfe=0.5, mae=2.0)
    assert label == "bad"
    assert error == "late_entry"


def test_bump_policy_increments_minor_and_clamps_threshold():
    current = PolicySnapshot(version="1.2", confidence_threshold=50.0)

    bumped_high = bump_policy(current, delta=60.0)
    assert bumped_high.version == "1.3"
    assert bumped_high.confidence_threshold == 100.0

    bumped_low = bump_policy(current, delta=-80.0)
    assert bumped_low.version == "1.3"
    assert bumped_low.confidence_threshold == 0.0


def test_bump_policy_rejects_invalid_version_format():
    current = PolicySnapshot(version="1.a", confidence_threshold=50.0)

    with pytest.raises(ValueError, match="invalid_version_format"):
        bump_policy(current, delta=1.0)


@pytest.mark.parametrize("version", ["a.1", "1.-1"])
def test_bump_policy_rejects_non_numeric_version_parts(version):
    current = PolicySnapshot(version=version, confidence_threshold=50.0)

    with pytest.raises(ValueError, match="invalid_version_format"):
        bump_policy(current, delta=1.0)
