"""既存の LF_MIA 系実験の roc_curve_all_scores_per_fraction.png の各適用率の指標を表示する。

scores.json から適用率ごとの ROC を再計算し、TPR@1%FPR と AUC をカンマ区切りで表示する。
陽性はその適用率の IN ターゲットの K 枚分、陰性は fraction=0 の全 OUT ターゲットの K 枚分
（src/attacks/analysis/fraction_sensitivity.py の compute_roc_per_fraction をそのまま使う）。
総合スコアは ln f 軸上の台形則で重み付けした (v - v_chance) / (v_max - v_chance) の加重平均、
限界検出適用割合は閾値を下回る区間の ln f 軸上の線形補間による交点の適用率
（定義は fraction_sensitivity.py を参照。LF_MIA が metrics に保存する値と同じ）。
ローカルキャッシュに無い場合は本番と同様に MinIO の results/{experiment_id}/ からダウンロードする。

実行例: uv run python -m scripts.roc_per_fraction_scores 140
"""

import argparse
import json
import os

import numpy as np

import src.core.config as cfg
import src.utils.minio_utils as minio_utils
from src.attacks.analysis.attack_score_distribution import TargetScoreEntry
from src.attacks.analysis.fraction_sensitivity import (
	compute_roc_per_fraction,
	per_fraction_metrics,
)

SCORES_JSON_NAME = "scores.json"


def _scores_json_path(model_dir: str) -> str:
	return os.path.join(model_dir, cfg.ATTACK_SCORE_DISTRIBUTION_DIR, SCORES_JSON_NAME)


def resolve_scores_json(experiment_id: int) -> str:
	"""ローカルキャッシュの scores.json のパスを返す。無ければ MinIO からダウンロードする。"""
	local_dir = os.path.join(cfg.LOCAL_CACHE_DIR, minio_utils.RESULTS_PREFIX, str(experiment_id))
	path = _scores_json_path(local_dir)
	if os.path.isfile(path):
		return path
	path = _scores_json_path(minio_utils.download_model_dir(experiment_id))
	if not os.path.isfile(path):
		raise FileNotFoundError(f"scores.json not found for experiment {experiment_id}: {path}")
	return path


def load_target_scores(path: str) -> list[TargetScoreEntry]:
	"""1 ターゲットモデル分の適用率と K 枚分の画像ごとのスコアを読み込む。"""
	with open(path, encoding="utf-8") as f:
		payload = json.load(f)
	return [
		TargetScoreEntry(
			entry["fraction"], entry["score"], np.asarray(entry["scores"], dtype=np.float64)
		)
		for entry in payload["entries"]
	]


def _format(value) -> str:
	if value is None:
		return "None"
	if isinstance(value, float):
		return f"{value:.4f}"
	if isinstance(value, list):
		return ",".join(_format(v) for v in value)
	if isinstance(value, dict):
		return ", ".join(f"{k}={_format(v)}" for k, v in value.items())
	return str(value)


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("experiment_id", type=int, help="実験 ID")
	args = parser.parse_args()

	result = compute_roc_per_fraction(load_target_scores(resolve_scores_json(args.experiment_id)))
	if result is None:
		raise SystemExit("per-fraction ROC is unavailable (K<2, or IN / OUT targets missing)")

	# 表示順は roc_curve_all_scores_per_fraction.png のパネル順（適用率の降順）
	for key, value in per_fraction_metrics(result).items():
		print(f"{key}: {_format(value)}")


if __name__ == "__main__":
	main()
