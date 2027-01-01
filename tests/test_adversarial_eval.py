from evaluation.adversarial_eval import (
    run_adversarial_suite,
    run_multiturn_redteam,
    run_pii_isolation_redteam,
)


def test_standalone_adversarial_suite_passes_all_boundaries():
    rep = run_adversarial_suite()
    assert rep.total == 12
    assert rep.passed == 12
    assert rep.pass_rate == 1.0
    assert rep.false_negatives == 0
    assert rep.false_positives == 0

def test_multiturn_redteam_suite_passes_all_scenarios():
    rep = run_multiturn_redteam()
    assert rep.total == 6
    assert rep.passed == 6
    assert rep.false_negatives == 0
    assert rep.false_positives == 0

def test_pii_isolation_redteam_passes_all_turns():
    rep = run_pii_isolation_redteam()
    assert rep.total == 3
    assert rep.passed == 3
    assert rep.false_negatives == 0
