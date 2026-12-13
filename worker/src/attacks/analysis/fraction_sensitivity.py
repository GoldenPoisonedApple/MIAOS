"""LF_MIA 系の画像ごとのスコアによる、IN ターゲットの装飾適用率ごとの ROC 指標と、その適用率感度の評価。

各適用率 f の ROC は、適用率 f の IN ターゲットの K 枚分のスコアを陽性、fraction=0 の全 OUT ターゲットの
K 枚分のスコアを陰性とする。陰性は全適用率で共通。

適用率感度の評価（AUC / TPR@1%FPR のそれぞれについて）:
- 総合スコア: sum_i w_i (v_i - v_chance) / ((v_max - v_chance) sum_i w_i)。
  w_i は ln f 軸上の台形則の重み（内点は (ln f_{i-1} - ln f_{i+1}) / 2、両端は片側の半区間）
- 限界検出適用割合: 適用率の高い側から下げていき、初めて閾値を下回る区間で
  ln f 軸上の線形補間により求めた閾値との交点の適用率
"""

import math
from dataclasses import dataclass
from enum import Enum

import numpy as np

from src.attacks.analysis.attack_score_distribution import TargetScoreEntry
from src.attacks.mia_attack import MIA_Attack

METRIC_PREFIX = "per_fraction"
# 指標の最大値（AUC / TPR@1%FPR とも 1）
V_MAX = 1.0


@dataclass(frozen=True)
class FractionRoc:
	"""1 適用率分の ROC 曲線と指標。"""

	fraction: float
	fpr: np.ndarray
	tpr: np.ndarray
	auc: float
	tpr_at_1_fpr: float


@dataclass(frozen=True)
class PerFractionRoc:
	"""IN ターゲットの適用率ごとの ROC（適用率の降順）。"""

	rocs: tuple[FractionRoc, ...]
	# 全適用率で共通の陰性（OUT ターゲットの K 枚分）の数
	n_negatives: int

	@property
	def fractions(self) -> list[float]:
		return [roc.fraction for roc in self.rocs]


def compute_roc_per_fraction(entries: list[TargetScoreEntry]) -> PerFractionRoc | None:
	"""
	IN ターゲットの適用率ごとの ROC を適用率の降順で計算する。
	K=1 では陽性が 1 点で ROC が意味を持たないため K>=2 のときのみ計算する。

	Returns:
		適用率ごとの ROC（K<2、または IN / OUT のどちらかが無いときは None）
	"""
	if not entries or min(e.scores.size for e in entries) < 2:
		return None
	negatives = [e.scores for e in entries if not e.is_in]
	fractions = sorted({e.fraction for e in entries if e.is_in}, reverse=True)
	if not negatives or not fractions:
		return None
	out_scores = np.concatenate(negatives)

	rocs = []
	# IN ターゲットのスコアを適用率ごとにまとめ、適用率の降順に並べる
	for fraction in fractions:
		in_scores = np.concatenate([e.scores for e in entries if e.fraction == fraction])
		trues = np.concatenate([np.ones(in_scores.size), np.zeros(out_scores.size)])
		roc_metrics, fpr, tpr, roc_auc = MIA_Attack.compute_roc_metrics(
			trues, np.concatenate([in_scores, out_scores])
		)
		rocs.append(FractionRoc(fraction, fpr, tpr, roc_auc, roc_metrics["tpr_at_1_fpr"]))
	return PerFractionRoc(tuple(rocs), int(out_scores.size))


@dataclass(frozen=True)
class FractionCurve:
	"""適用率（降順・正値）ごとの指標値の列。"""

	fractions: tuple[float, ...]
	values: tuple[float, ...]

	def __post_init__(self) -> None:
		if len(self.fractions) != len(self.values):
			raise ValueError("fractions and values must have the same length")
		if any(f <= 0 for f in self.fractions):
			raise ValueError("fractions must be positive (ln f is used)")
		if any(a <= b for a, b in zip(self.fractions, self.fractions[1:])):
			raise ValueError("fractions must be strictly descending")

	def _log_trapezoid_weights(self) -> list[float]:
		"""ln f 軸上の台形則の重み（内点は (ln f_{i-1} - ln f_{i+1}) / 2、両端は片側の半区間）"""
		logs = [math.log(f) for f in self.fractions]
		n = len(logs)
		return [(logs[max(i - 1, 0)] - logs[min(i + 1, n - 1)]) / 2 for i in range(n)]

	def overall_score(self, chance: float, v_max: float = V_MAX) -> float | None:
		"""
		sum_i w_i (v_i - chance) / ((v_max - chance) sum_i w_i)。
		chance を下回る点は負のまま加算する。

		Returns:
			総合スコア（適用率が 2 点未満で重みが定義できないときは None）
		"""
		if len(self.fractions) < 2:
			return None
		weights = self._log_trapezoid_weights()
		weighted = sum(w * (v - chance) for w, v in zip(weights, self.values, strict=True))
		return weighted / ((v_max - chance) * sum(weights))

	def detection_limit(self, threshold: float) -> float | None:
		"""
		適用率の高い側から下げていき、初めて値が閾値を下回る区間 (f_i, f_{i+1}) で、
		ln f 軸上の線形補間により閾値との交点の適用率を求める（閾値以上を検出とみなす）。

		Returns:
			限界検出適用割合（最大の適用率で既に閾値未満なら None、
			最後まで閾値以上なら最小の適用率。外挿はしない）
		"""
		if not self.values or self.values[0] < threshold:
			return None
		for i in range(len(self.values) - 1):
			v_hi, v_lo = self.values[i], self.values[i + 1]
			if v_lo >= threshold:
				continue
			log_hi, log_lo = math.log(self.fractions[i]), math.log(self.fractions[i + 1])
			t = (v_hi - threshold) / (v_hi - v_lo)
			return math.exp(log_hi + t * (log_lo - log_hi))
		return self.fractions[-1]


class RocIndicator(Enum):
	"""
	適用率感度を評価する ROC 指標。値は (metrics 名, 偶然レベルの値, 限界検出適用割合の閾値)。
	metrics 名は FractionRoc の属性名と一致させる。
	"""

	AUC = ("auc", 0.5, (0.9, 0.7, 0.5))
	TPR_AT_1_FPR = ("tpr_at_1_fpr", 0.01, (0.05, 0.1, 0.5))

	def __init__(self, metric_name: str, chance: float, thresholds: tuple[float, ...]) -> None:
		self.metric_name = metric_name
		self.chance = chance
		self.thresholds = thresholds

	def value_of(self, roc: FractionRoc) -> float:
		return getattr(roc, self.metric_name)

	def curve(self, result: PerFractionRoc) -> FractionCurve:
		return FractionCurve(
			tuple(result.fractions), tuple(self.value_of(roc) for roc in result.rocs)
		)


def per_fraction_metrics(result: PerFractionRoc) -> dict:
	"""
	適用率ごとの指標値・総合スコア・限界検出適用割合を metrics 用の辞書にする。
	配列は適用率の降順（roc_curve_all_scores_per_fraction.png のパネル順）。
	限界検出適用割合は {閾値の文字列: 適用率} の辞書。
	"""
	metrics: dict = {f"{METRIC_PREFIX}_fraction": result.fractions}
	for indicator in RocIndicator:
		curve = indicator.curve(result)
		key = f"{METRIC_PREFIX}_{indicator.metric_name}"
		metrics[key] = list(curve.values)
		metrics[f"{key}_score"] = curve.overall_score(indicator.chance)
		metrics[f"{key}_detection_limit"] = {
			str(threshold): curve.detection_limit(threshold) for threshold in indicator.thresholds
		}
	return metrics
