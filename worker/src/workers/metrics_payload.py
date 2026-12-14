"""metrics を API 送信用の other_metrics 辞書へ変換する。

celery_tasks（実験完了時の結果反映）と maintenance（既存実験への追記）で同じ変換にそろえるため、
torch / Celery に依存しないモジュールに置く。
"""

# UpdateResultsRequest のトップレベルに載せる metrics キー（それ以外は other_metrics へ）
TOP_LEVEL_METRIC_KEYS = frozenset({
    "global_auc",
    "tpr_at_01_fpr",
    "tpr_at_1_fpr",
    "threshold_at_01_fpr",
    "threshold_at_1_fpr",
    "total_time_sec",
})


def _json_safe_metric_value(value):
    """API 送信用に metrics 値を JSON 直列化可能な型へ変換する。"""
    if value is None:
        return None
    if hasattr(value, "item") and callable(value.item):
        return value.item()
    if hasattr(value, "tolist") and callable(value.tolist):
        return value.tolist()
    if isinstance(value, (list, tuple)):
        return [_json_safe_metric_value(v) for v in value]
    if isinstance(value, dict):
        return {k: _json_safe_metric_value(v) for k, v in value.items()}
    return value


def other_metrics_dict(metrics: dict) -> dict:
    """トップレベル以外かつ値が None でない metrics を、JSON 直列化可能な辞書にする。"""
    return {
        k: _json_safe_metric_value(v)
        for k, v in metrics.items()
        if k not in TOP_LEVEL_METRIC_KEYS and v is not None
    }
