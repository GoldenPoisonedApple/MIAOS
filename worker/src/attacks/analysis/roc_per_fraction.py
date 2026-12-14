"""LF_MIA 系の画像ごとのスコアによる、IN ターゲットの装飾適用率ごとの ROC。

各パネルは適用率 f の IN ターゲットの K 枚分のスコアを陽性、fraction=0 の全 OUT ターゲットの
K 枚分のスコアを陰性とした ROC（log-log）。陰性は全パネルで共通。
ROC の計算は fraction_sensitivity.compute_roc_per_fraction が担い、ここでは描画のみ行う。
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.attacks.analysis.fraction_sensitivity import PerFractionRoc

NCOLS = 4
# 既存の roc_curve_all_scores.png と同じ log-log の表示範囲
AXIS_MIN = 1e-5
TPR_AXIS_MAX = 1.05
MARKED_FPR = 0.01


def plot_roc_per_fraction(result: PerFractionRoc, output_path: str | Path) -> None:
	"""
	適用率ごとの ROC を 4 列のパネル（12 段階で 3x4）にまとめて出力する。
	K>=2 のときのみ出力する（K=1 では陽性が 1 点で ROC が意味を持たない）。
	この条件は compute_roc_per_fraction が None を返すことで判定する。
	"""
	nrows = math.ceil(len(result.rocs) / NCOLS)
	fig, axes = plt.subplots(
		nrows, NCOLS, figsize=(4 * NCOLS, 4 * nrows), sharex=True, sharey=True, squeeze=False
	)
	flat_axes = axes.flatten()
	for ax, roc in zip(flat_axes, result.rocs):
		ax.plot(roc.fpr, roc.tpr, color="green", lw=1, marker="o", markersize=2)
		ax.plot([AXIS_MIN, 1], [AXIS_MIN, 1], color="navy", lw=1, linestyle="--")
		ax.axvline(x=MARKED_FPR, linestyle="--", linewidth=1, color="blue")
		ax.set_xscale("log")
		ax.set_yscale("log")
		ax.set_xlim([AXIS_MIN, 1.0])
		ax.set_ylim([AXIS_MIN, TPR_AXIS_MAX])
		ax.set_title(
			f"fraction={roc.fraction}\nAUC={roc.auc:.4f}, TPR@1%FPR={roc.tpr_at_1_fpr:.4f}",
			fontsize=10,
		)
		ax.grid(True, which="both", ls="--", alpha=0.5)
	# 余ったパネルは非表示
	for ax in flat_axes[len(result.rocs):]:
		ax.set_visible(False)

	fig.supxlabel("False Positive Rate (FPR)")
	fig.supylabel("True Positive Rate (TPR)")
	fig.suptitle(
		f"LF MIA ROC per target fraction over per-image scores (Log-Log Scale)\n"
		f"positive: K scores of the fraction, negative: all OUT targets (n={result.n_negatives}); "
		f"dashed: random guess / 1% FPR"
	)
	fig.tight_layout()
	fig.savefig(output_path, dpi=200, bbox_inches="tight")
	plt.close(fig)
