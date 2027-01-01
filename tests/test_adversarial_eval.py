from evaluation.adversarial_eval import run_adversarial_suite


def test_standalone_adversarial_suite_passes_all_boundaries():
    rep = run_adversarial_suite()
    assert rep.total == 12
    assert rep.passed == 12
    assert rep.pass_rate == 1.0
    assert rep.false_negatives == 0
    assert rep.false_positives == 0
