"""Tests for the 25x25 per-depth re-tune (review item 1.10)."""
import optuna
import pytest

from regression25_retune import make_model, suggest_params


def test_xgboost_params_reach_the_model():
    p = suggest_params(optuna.trial.FixedTrial(dict(
        n_estimators=150, max_depth=4, learning_rate=0.05, subsample=0.6, colsample_bytree=0.7,
        min_child_weight=3, reg_lambda=1.0, reg_alpha=0.01)), 'xgboost')
    est = make_model('xgboost', p, n_jobs=2).estimator   # MultiOutputRegressor wraps one XGBRegressor per target
    assert est.n_estimators == 150 and est.max_depth == 4 and est.min_child_weight == 3
    assert est.n_jobs == 2 and est.random_state == 42


def test_rf_params_reach_the_model_and_replace_the_tuned_set():
    p = suggest_params(optuna.trial.FixedTrial(dict(
        n_estimators=100, max_depth=10, min_samples_leaf=7, min_samples_split=4, max_features='sqrt')), 'rf')
    m = make_model('rf', p, n_jobs=2)
    assert (m.n_estimators, m.max_depth, m.min_samples_leaf, m.max_features) == (100, 10, 7, 'sqrt')
    import pipelines.multi_user_pipeline_regression as reg
    assert set(reg.TUNED_PARAMS) == {'rf'}     # no stale xgboost set left behind


def test_unknown_model_is_rejected():
    with pytest.raises(ValueError):
        suggest_params(optuna.trial.FixedTrial({}), 'mlp')
