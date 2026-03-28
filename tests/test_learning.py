from services.learning.labeler import label_outcome


def test_label_outcome_good_when_tp_hit_without_sl():
    label, error = label_outcome(hit_tp=True, hit_sl=False, mfe=2.0, mae=0.5)
    assert label == "good"
    assert error == "none"
