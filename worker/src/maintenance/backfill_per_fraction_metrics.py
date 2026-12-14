"""既存の LF_MIA 系実験の other_metrics に per_fraction_* を追記する（一度だけ手動実行するバックフィル）。

対象は roc_curve_all_scores_per_fraction.png を持つ SUCCEEDED の実験のうち、per_fraction_* をまだ持たないもの。
MinIO の results/{experiment_id}/attack_score_distribution/scores.json から
LF_MIA と同じ compute_roc_per_fraction / per_fraction_metrics で再計算し、
PATCH /api/experiments/{id}/other_metrics（追記専用。既存キーとの重複は 409）で追記する。
JSON 化は実験完了時の結果反映と同じ metrics_payload.other_metrics_dict を通す。

実行例（本番 worker コンテナ内）:
	uv run --frozen python -m src.maintenance.backfill_per_fraction_metrics --dry-run
	uv run --frozen python -m src.maintenance.backfill_per_fraction_metrics
"""

import argparse
import logging
from collections.abc import Iterator
from dataclasses import dataclass, field
from http import HTTPStatus

import src.core.config as cfg
import src.utils.minio_utils as minio_utils
from src.attacks.analysis.attack_score_distribution import SCORES_JSON_NAME, load_scores_json
from src.attacks.analysis.fraction_sensitivity import (
	METRIC_PREFIX,
	compute_roc_per_fraction,
	per_fraction_metrics,
)
from src.server_client import Client
from src.server_client.api.experiments import append_other_metrics, get_all_experiments
from src.server_client.models import (
	AppendOtherMetricsRequest,
	AppendOtherMetricsRequestOtherMetrics,
	ExperimentPageResponse,
	ExperimentStatus,
	Model,
)
from src.server_client.types import Unset
from src.workers.metrics_payload import other_metrics_dict

logger = logging.getLogger(__name__)

# per_fraction_* を出力した実験に必ず存在するファイル（files のキーは結果ディレクトリからの相対パス）
PER_FRACTION_ROC_FILE = "roc_curve_all_scores_per_fraction.png"
# 追記済みかの判定に使うキー（per_fraction_metrics が常に出力する）
PER_FRACTION_MARKER_KEY = f"{METRIC_PREFIX}_fraction"
# MinIO の results/{experiment_id}/ からの scores.json の相対パス
SCORES_JSON_RELATIVE_PATH = f"{cfg.ATTACK_SCORE_DISTRIBUTION_DIR}/{SCORES_JSON_NAME}"
# 一覧取得の 1 ページあたり件数（API の上限）
PAGE_LIMIT = 100


@dataclass
class BackfillSummary:
	"""バックフィル結果の集計。"""

	appended: list[int] = field(default_factory=list)
	skipped: list[int] = field(default_factory=list)
	failed: list[int] = field(default_factory=list)

	def log(self) -> None:
		logger.info(
			"appended=%d, skipped=%d, failed=%d",
			len(self.appended),
			len(self.skipped),
			len(self.failed),
		)
		if self.failed:
			logger.info("failed experiment ids: %s", self.failed)


def _keys(value) -> set[str]:
	"""Model の files / other_metrics（未設定は None / Unset）のキー集合。"""
	if value is None or isinstance(value, Unset):
		return set()
	return set(value.to_dict())


def iter_experiments(client: Client) -> Iterator[Model]:
	"""全実験をページ順に返す。"""
	page = 1
	while True:
		response = get_all_experiments.sync(client=client, page=page, limit=PAGE_LIMIT)
		if not isinstance(response, ExperimentPageResponse):
			raise RuntimeError(f"failed to list experiments (page={page})")
		yield from response.items
		if not response.items or page * PAGE_LIMIT >= response.total:
			return
		page += 1


def needs_backfill(experiment: Model) -> bool:
	"""per_fraction の ROC を出力済みの SUCCEEDED 実験で、per_fraction_* が未追記なら True。"""
	return (
		experiment.status == ExperimentStatus.SUCCEEDED
		and PER_FRACTION_ROC_FILE in _keys(experiment.files)
		and PER_FRACTION_MARKER_KEY not in _keys(experiment.other_metrics)
	)


def compute_metrics(experiment_id: int) -> dict | None:
	"""
	scores.json から per_fraction_* を再計算し、other_metrics として送る辞書にする。

	Returns:
		追記する metrics（K<2、または IN / OUT のどちらかが無いときは None）
	"""
	# scores.json だけを取得する（results/{experiment_id}/ 配下のモデル重みは取得しない）
	path = minio_utils.download_result_file(experiment_id, SCORES_JSON_RELATIVE_PATH)
	result = compute_roc_per_fraction(load_scores_json(path))
	if result is None:
		return None
	return other_metrics_dict(per_fraction_metrics(result))


def append(client: Client, experiment_id: int, metrics: dict) -> HTTPStatus:
	"""metrics を追記し、レスポンスのステータスを返す。"""
	body = AppendOtherMetricsRequest(
		other_metrics=AppendOtherMetricsRequestOtherMetrics.from_dict(metrics)
	)
	response = append_other_metrics.sync_detailed(experiment_id, client=client, body=body)
	return response.status_code


def backfill(client: Client, dry_run: bool) -> BackfillSummary:
	summary = BackfillSummary()
	for experiment in iter_experiments(client):
		if not needs_backfill(experiment):
			continue
		experiment_id = experiment.id
		try:
			metrics = compute_metrics(experiment_id)
		except Exception:
			logger.exception("experiment %d: failed to compute per-fraction metrics", experiment_id)
			summary.failed.append(experiment_id)
			continue
		if metrics is None:
			logger.warning("experiment %d: per-fraction ROC is unavailable, skipped", experiment_id)
			summary.skipped.append(experiment_id)
			continue

		if dry_run:
			logger.info("experiment %d (dry-run): %s", experiment_id, metrics)
			summary.appended.append(experiment_id)
			continue
		status = append(client, experiment_id, metrics)
		if status == HTTPStatus.OK:
			logger.info("experiment %d: appended %s", experiment_id, sorted(metrics))
			summary.appended.append(experiment_id)
		else:
			logger.error("experiment %d: append failed (%d)", experiment_id, status)
			summary.failed.append(experiment_id)
	return summary


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument(
		"--dry-run", action="store_true", help="算出値を表示するだけで API には送信しない"
	)
	args = parser.parse_args()
	logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

	summary = backfill(Client(base_url=cfg._MIAOS_API_URL), args.dry_run)
	summary.log()
	if args.dry_run:
		logger.info("dry-run: appended は追記対象の件数（API には送信していない）")
	if summary.failed:
		raise SystemExit(1)


if __name__ == "__main__":
	main()
