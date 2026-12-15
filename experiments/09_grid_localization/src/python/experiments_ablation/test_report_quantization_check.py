"""Tests for report_quantization_check.quantize_reports."""
import numpy as np
import pandas as pd

from report_quantization_check import quantize_reports


def _frame():
    return pd.DataFrame({
        'user_id': [1, 1, 1, 2, 2],
        'rss': np.array([-80.26, -79.74, -81.5, -60.49, -60.51], dtype=np.float32),
        'sinr': np.array([3.1, 3.3, -2.74, 10.0, 9.76], dtype=np.float32),
        'aoa_azimuth': np.array([10.0, 15.0, 15.0, 40.0, 45.0], dtype=np.float32),
        'aoa_elevation': np.array([5.0, 5.0, 10.0, 0.0, 5.0], dtype=np.float32),
        'delta_t': np.array([2.0, 2.0, 2.0, 1.0, 1.0], dtype=np.float32),
    })


def test_steps_are_one_and_half_db():
    q = quantize_reports(_frame())
    np.testing.assert_allclose(q['rss'], [-80.0, -80.0, -82.0, -60.0, -61.0])
    np.testing.assert_allclose(q['sinr'], [3.0, 3.5, -2.5, 10.0, 10.0])


def test_derived_channels_follow_the_quantized_rss():
    q = quantize_reports(_frame())
    # first differences per user, divided by delta_t; the first report of each user gets 0
    np.testing.assert_allclose(q['d_rss'], [0.0, 0.0, -1.0, 0.0, -1.0])
    r = 10.0 ** ((-45.0 - q['rss']) / 28.0)
    np.testing.assert_allclose(q['ray_x'], r * q['sin_az'] * q['cos_el'], rtol=1e-5)


def test_clip_saturates_at_the_report_range():
    df = _frame()
    df['rss'] = np.array([-160.2, -80.26, -30.4, -20.0, -156.0], dtype=np.float32)
    df['sinr'] = np.array([-30.0, -23.1, 3.3, 40.2, 55.0], dtype=np.float32)
    q = quantize_reports(df, clip=True)
    # TS 38.133 L3 ranges: SS-RSRP -156 to -31 dBm, SS-SINR -23 to 40 dB; values outside report the edge
    np.testing.assert_allclose(q['rss'], [-156.0, -80.0, -31.0, -31.0, -156.0])
    np.testing.assert_allclose(q['sinr'], [-23.0, -23.0, 3.5, 40.0, 40.0])


def test_no_clip_by_default():
    df = _frame()
    df['sinr'] = np.array([-30.0, -23.1, 3.3, 40.2, 55.0], dtype=np.float32)
    np.testing.assert_allclose(quantize_reports(df)['sinr'], [-30.0, -23.0, 3.5, 40.0, 55.0])


def test_input_frame_is_not_changed():
    df = _frame()
    before = df.copy()
    quantize_reports(df)
    pd.testing.assert_frame_equal(df, before)
