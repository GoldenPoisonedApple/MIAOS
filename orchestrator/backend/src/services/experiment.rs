use crate::dto::experiment::{
  AppendOtherMetricsRequest, ClaimExperimentRequest, CreateExperimentRequest,
  ExperimentPageResponse, UpdateResultsRequest,
};

/// 実験一覧の 1 ページあたり件数（最大 100、仕様どおりクランプ）
#[derive(Clone, Copy)]
struct PageSize(u64);

impl PageSize {
  const MAX: u64 = 100;
  const DEFAULT: u64 = 100;

  fn normalize(limit: i32) -> Self {
    let value = if limit <= 0 {
      Self::DEFAULT
    } else {
      limit.min(Self::MAX as i32) as u64
    };
    Self(value)
  }

  fn as_u64(self) -> u64 {
    self.0
  }

  fn as_i32(self) -> i32 {
    self.0 as i32
  }
}
use crate::dto::task::CreateTaskRequest;
use crate::entities::experiment::Model;
use crate::entities::task::Task;
use crate::error::ServerError;
use crate::repositories::experiment::ExperimentRepositoryTrait;
use crate::repositories::task::TaskRepositoryTrait;
use time::OffsetDateTime;
use uuid::Uuid;

/// ビジネスロジックを担当するサービス
pub struct ExperimentService<E: ExperimentRepositoryTrait, T: TaskRepositoryTrait> {
  experiment_repository: E,
  task_repository: T,
}

impl<E: ExperimentRepositoryTrait, T: TaskRepositoryTrait> ExperimentService<E, T> {
  pub fn new(experiment_repository: E, task_repository: T) -> Self {
    Self {
      experiment_repository,
      task_repository,
    }
  }

  /// 実験の作成
  /// * request: CreateExperimentRequest - 実験の作成リクエスト
  /// * 戻り値: Result<Model, sea_orm::DbErr> - 実験の作成結果
  pub async fn create_experiment(
    &self,
    request: CreateExperimentRequest,
  ) -> Result<Model, ServerError> {
    // 実験条件登録
    let result = self.experiment_repository.create(request).await?;
    // タスクリクエスト作成
    let task_request = CreateTaskRequest::from(&result);
    // タスク登録
    match self.task_repository.create_task(task_request).await {
      Ok(_) => Ok(result),
      // ロールバック: タスク登録に失敗した場合は実験を削除
      Err(e) => {
        if let Err(rollback_err) = self.experiment_repository.delete_from_id(result.id).await {
          // 補償すら失敗した場合
          tracing::error!(
            "Failed to rollback experiment {}: {}",
            result.id,
            rollback_err
          );
        }
        Err(e)
      }
    }
  }

  /// 実験の結果反映
  /// * request: UpdateResultsRequest - 実験の結果更新リクエスト
  /// * 戻り値: Result<Model, ServerError> - 実験の結果更新結果
  pub async fn reflect_experiment_results(
    &self,
    request: UpdateResultsRequest,
  ) -> Result<Model, ServerError> {
    // 更新対象取得
    let mut model = self
      .experiment_repository
      .find_by_id(request.experiment_id)
      .await?;
    // 結果反映
    model.complete(request, OffsetDateTime::now_utc())?;
    // 更新
    self.experiment_repository.update(model).await
  }

  /// その他のメトリクスの追記
  /// * id: i64 - 追記する実験のID
  /// * request: AppendOtherMetricsRequest - メトリクスの追記リクエスト
  /// * 戻り値: Result<Model, ServerError> - メトリクスの追記結果
  pub async fn append_other_metrics(
    &self,
    id: i64,
    request: AppendOtherMetricsRequest,
  ) -> Result<Model, ServerError> {
    // 更新対象取得
    let mut model = self.experiment_repository.find_by_id(id).await?;
    // 追記
    model.append_other_metrics(request.other_metrics)?;
    // 更新
    self.experiment_repository.update(model).await
  }

  /// 処理取得の報告
  /// * request: ClaimExperimentRequest - 処理取得の報告リクエスト
  /// * 戻り値: Result<Model, ServerError> - 処理取得の報告結果
  pub async fn claim_experiment(
    &self,
    request: ClaimExperimentRequest,
  ) -> Result<Model, ServerError> {
    // 更新対象取得
    let mut model = self.experiment_repository.find_by_id(request.id).await?;
    // 処理取得の報告
    model.claim(request)?;
    // 更新
    self.experiment_repository.update(model).await
  }

  /// 実験の一覧取得
  /// * 戻り値: Result<Vec<Model>, ServerError> - 実験の一覧取得結果
  pub async fn get_all_experiments(&self) -> Result<Vec<Model>, ServerError> {
    self.experiment_repository.find_all().await
  }

  /// ページング最大ページ数
  /// total == 0 のとき 1
  /// total > 0 のとき total / limit の切り上げ
  fn experiments_page_max(total: u64, limit: u64) -> u64 {
    if total == 0 {
      1
    } else {
      total.div_ceil(limit)
    }
  }

  /// ページング付き実験一覧
  /// page == 0 のとき最終ページを返す（レスポンスの page は実際のページ番号）
  pub async fn get_experiments_page(
    &self,
    page: i32,
    limit: i32,
  ) -> Result<ExperimentPageResponse, ServerError> {
    if page < 0 {
      return Err(ServerError::InvalidPath("page must be >= 0".to_string()));
    }

    let page_size = PageSize::normalize(limit);
    let limit_u64 = page_size.as_u64();
    let total_u64 = self.experiment_repository.count().await?;
    let page_max = Self::experiments_page_max(total_u64, limit_u64);

    let resolved_page = if page == 0 { page_max } else { page as u64 };

    let items = if page >= 1 && resolved_page > page_max {
      Vec::new()
    } else {
      let offset = (resolved_page - 1) * limit_u64;
      self
        .experiment_repository
        .find_page(limit_u64, offset)
        .await?
    };

    Ok(ExperimentPageResponse {
      items,
      total: total_u64 as i64,
      page: resolved_page as i32,
      limit: page_size.as_i32(),
    })
  }

  /// タスクの一覧取得
  /// * 戻り値: Result<Vec<Task>, ServerError> - タスクの一覧取得結果
  pub async fn get_all_tasks(&self) -> Result<Vec<Task>, ServerError> {
    self.task_repository.find_all_tasks().await
  }

  /// 実験の再実行
  /// * id: i64 - 再実行する実験のID
  /// * 戻り値: Result<Model, ServerError> - リセット後の実験
  pub async fn rerun_experiment(&self, id: i64) -> Result<Model, ServerError> {
    let mut model = self.experiment_repository.find_by_id(id).await?;
    // タスク削除
    self.delete_tasks_for_experiment(id).await?;
    // 実験リセット
    model.reset_for_rerun();
    let model = self.experiment_repository.update(model).await?;
    // タスク作成
    let task_request = CreateTaskRequest::from(&model);
    self.task_repository.create_task(task_request).await?;
    Ok(model)
  }

  /// 指定 experiment_id に紐づく Redis タスクを削除する
  async fn delete_tasks_for_experiment(&self, id: i64) -> Result<(), ServerError> {
    let tasks = self.task_repository.find_all_tasks().await?;
    for task in tasks {
      if task.experiment_id == id {
        self.task_repository.delete_by_id(task.id).await?;
      }
    }
    Ok(())
  }
  /// 指定IDの実験を削除 タスクも一緒に削除する
  /// * id: i64 - 削除する実験のID
  /// * 戻り値: Result<u64, ServerError> - 実験の削除結果
  pub async fn delete_experiment_by_id(&self, id: i64) -> Result<u64, ServerError> {
    let result = self.experiment_repository.delete_from_id(id).await?;
    // タスクも一緒に削除する
    self.delete_tasks_for_experiment(id).await?;
    Ok(result)
  }

  /// 指定IDのタスクを削除
  /// * id: Uuid - 削除するタスクのID
  /// * 戻り値: Result<u64, ServerError> - タスクの削除結果
  pub async fn delete_task_by_id(&self, id: Uuid) -> Result<u64, ServerError> {
    self.task_repository.delete_by_id(id).await
  }
}

#[cfg(test)]
mod tests {
  use super::*;
  use crate::config::app::AppConfig;
  use crate::entities::experiment::ExperimentStatus;
  use crate::infrastructure::{establish_celery_app, establish_redis_connection};
  use crate::repositories::experiment::ExperimentRepository;
  use crate::repositories::task::TaskRepository;
  use crate::test_utils::{
    create_experiment_request_factory, remove_test_tasks, update_experiment_request_factory,
  };
  use sea_orm::SqlxPostgresConnector;

  /// テストの前処理
  async fn setup(pool: sqlx::PgPool) -> ExperimentService<ExperimentRepository, TaskRepository> {
    // 実験リポジトリ
    let db = SqlxPostgresConnector::from_sqlx_postgres_pool(pool);
    let experiment_repository = ExperimentRepository::new(db);
    // タスクリポジトリ
    let config = AppConfig::test_defaults().unwrap();
    let redis_pool = establish_redis_connection(&config).await.unwrap();
    let celery_app = establish_celery_app(&config).await.unwrap();
    let task_repository = TaskRepository::new(redis_pool, celery_app);

    // テストデータの削除
    remove_test_tasks(&task_repository).await;

    // サービスインスタンス作成
    ExperimentService::new(experiment_repository, task_repository)
  }

  /// task_repositoryのモック
  struct MockTaskRepository {}
  impl MockTaskRepository {
    pub fn new() -> Self {
      Self {}
    }
  }
  #[async_trait::async_trait]
  impl TaskRepositoryTrait for MockTaskRepository {
    async fn create_task(&self, _request: CreateTaskRequest) -> Result<Uuid, ServerError> {
      Err(ServerError::Internal(String::from("Failed to create task")))
    }
    async fn find_all_tasks(&self) -> Result<Vec<Task>, ServerError> {
      Ok(vec![])
    }
    async fn delete_by_id(&self, _id: Uuid) -> Result<u64, ServerError> {
      Ok(0)
    }
  }

  /// モックタスクリポジトリを使用したテストの前処理
  async fn setup_with_mock_task_repository(
    pool: sqlx::PgPool,
  ) -> ExperimentService<ExperimentRepository, MockTaskRepository> {
    // 実験リポジトリ
    let db = SqlxPostgresConnector::from_sqlx_postgres_pool(pool);
    let experiment_repository = ExperimentRepository::new(db);
    // タスクリポジトリ
    let task_repository = MockTaskRepository::new();

    // サービスインスタンス作成
    ExperimentService::new(experiment_repository, task_repository)
  }

  /// 実験の作成テスト
  #[sqlx::test]
  async fn test_create(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let request = create_experiment_request_factory("test_experiment");
    let experiment_total = service
      .experiment_repository
      .find_all()
      .await
      .unwrap()
      .len();
    let task_total = service
      .task_repository
      .find_all_tasks()
      .await
      .unwrap()
      .len();
    // Act
    let result = service.create_experiment(request).await.unwrap();
    // Assert
    assert_eq!(result.name, "test_experiment"); // 実験名が一致する事
    let experiments = service.experiment_repository.find_all().await.unwrap();
    let tasks = service.task_repository.find_all_tasks().await.unwrap();
    assert_eq!(experiments.len(), experiment_total + 1); // 実験の数が1増えている事
    assert_eq!(tasks.len(), task_total + 1); // タスクの数が1増えている事
    assert_eq!(
      tasks[task_total].args_keyword["_params"]["experiment_id"],
      result.id
    ); // タスクに同じ実験IDが設定されている事
    remove_test_tasks(&service.task_repository).await;
  }

  /// 実験の作成: 失敗時のロールバック
  #[sqlx::test]
  async fn create_should_rollback_on_task_creation_failure(pool: sqlx::PgPool) {
    // Arrange
    let service = setup_with_mock_task_repository(pool).await;
    let request = create_experiment_request_factory("test_experiment");
    // Act
    let result = service.create_experiment(request.clone()).await;
    // Assert
    assert!(result.is_err()); // エラー時
    let experiments = service.experiment_repository.find_all().await.unwrap();
    assert!(!experiments
      .iter()
      .any(|experiment| experiment.name == request.name)); // リクエストの実験が存在しない事
  }

  /// 実験の結果反映テスト
  #[sqlx::test]
  async fn test_reflect_experiment_results(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let experiment = service
      .experiment_repository
      .create(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap(); // 実験を作成
    let request = ClaimExperimentRequest {
      id: experiment.id,
      worker_name: "test_worker".to_string(),
    };
    service.claim_experiment(request).await.unwrap(); // 処理取得の報告
    let request = update_experiment_request_factory(experiment.id, ExperimentStatus::Succeeded);
    // Act
    let result = service.reflect_experiment_results(request).await.unwrap();
    // Assert
    assert_eq!(result.name, "test_experiment"); // 実験名が一致する事
    assert_eq!(result.status, ExperimentStatus::Succeeded); // ステータスがセットされていること
    assert!(result.completed_at.is_some()); // 完了時刻がセットされている事
    assert_eq!(result.worker_name, Some("test_worker".to_string())); // ワーカーがセットされていること
  }

  /// 実験の結果反映: FAILED
  #[sqlx::test]
  async fn test_reflect_experiment_results_failed(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let experiment = service
      .experiment_repository
      .create(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap(); // 実験を作成
    let request = ClaimExperimentRequest {
      id: experiment.id,
      worker_name: "test_worker".to_string(),
    };
    service.claim_experiment(request).await.unwrap(); // 処理取得の報告
    let mut request = update_experiment_request_factory(experiment.id, ExperimentStatus::Failed);
    request.error_message = Some("test_error".to_string());
    // Act
    let result = service.reflect_experiment_results(request).await.unwrap();
    // Assert
    assert_eq!(result.status, ExperimentStatus::Failed); // 失敗となっていること
    assert_eq!(result.error_message, Some("test_error".to_string())); // エラーメッセージがセットされていること
  }

  /// その他のメトリクスの追記テスト
  #[sqlx::test]
  async fn test_append_other_metrics(pool: sqlx::PgPool) {
    // Arrange
    let service = setup_with_mock_task_repository(pool).await;
    let experiment = service
      .experiment_repository
      .create(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap(); // 実験を作成
    let request = ClaimExperimentRequest {
      id: experiment.id,
      worker_name: "test_worker".to_string(),
    };
    service.claim_experiment(request).await.unwrap(); // 処理取得の報告
    let mut request = update_experiment_request_factory(experiment.id, ExperimentStatus::Succeeded);
    request.other_metrics = serde_json::json!({"attack_score": [0.1]});
    service.reflect_experiment_results(request).await.unwrap(); // 結果反映
    let request = AppendOtherMetricsRequest {
      other_metrics: serde_json::json!({"per_fraction_auc": [0.9]})
        .as_object()
        .cloned()
        .unwrap(),
    };
    // Act
    let result = service
      .append_other_metrics(experiment.id, request)
      .await
      .unwrap();
    // Assert
    let expected = serde_json::json!({"attack_score": [0.1], "per_fraction_auc": [0.9]});
    assert_eq!(result.other_metrics, Some(expected.clone())); // 既存を保ったまま追記されている事
    let stored = service
      .experiment_repository
      .find_by_id(experiment.id)
      .await
      .unwrap();
    assert_eq!(stored.other_metrics, Some(expected)); // DBに保存されている事
  }

  /// その他のメトリクスの追記: 結果が確定していない実験は追記できない
  #[sqlx::test]
  async fn test_append_other_metrics_not_succeeded(pool: sqlx::PgPool) {
    // Arrange
    let service = setup_with_mock_task_repository(pool).await;
    let experiment = service
      .experiment_repository
      .create(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap(); // 実験を作成
    let request = AppendOtherMetricsRequest {
      other_metrics: serde_json::json!({"per_fraction_auc": [0.9]})
        .as_object()
        .cloned()
        .unwrap(),
    };
    // Act
    let result = service.append_other_metrics(experiment.id, request).await;
    // Assert
    assert!(matches!(result.unwrap_err(), ServerError::Conflict(_)));
  }

  /// 処理取得の報告テスト
  #[sqlx::test]
  async fn test_claim_experiment(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let experiment = service
      .experiment_repository
      .create(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap(); // 実験を作成
    let request = ClaimExperimentRequest {
      id: experiment.id,
      worker_name: "test_worker".to_string(),
    };
    // Act
    let result = service.claim_experiment(request).await.unwrap();
    // Assert
    assert_eq!(result.status, ExperimentStatus::Running); // ステータスが実行中となっていること
    assert_eq!(result.worker_name, Some("test_worker".to_string())); // ワーカーがセットされていること
  }

  /// 実験の削除テスト
  #[sqlx::test]
  async fn test_delete_experiment_by_id(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let created_experiment = service
      .experiment_repository
      .create(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap(); // 実験を作成
                 // Act
    let result = service
      .delete_experiment_by_id(created_experiment.id)
      .await
      .unwrap();
    // Assert
    assert_eq!(result, 1); // 削除された実験の数が1件である事
    let experiments = service.experiment_repository.find_all().await.unwrap();
    assert!(!experiments
      .iter()
      .any(|experiment| experiment.id == created_experiment.id)); // 指定IDの実験が存在しない事
    let tasks = service.task_repository.find_all_tasks().await.unwrap();
    assert!(!tasks
      .iter()
      .any(|task| task.experiment_id == created_experiment.id)); // 指定IDの実験タスクが存在しない事
    remove_test_tasks(&service.task_repository).await;
  }

  /// 完了済み実験の再実行テスト
  #[sqlx::test]
  async fn test_rerun_from_succeeded(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let experiment = service
      .create_experiment(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap();
    service
      .claim_experiment(ClaimExperimentRequest {
        id: experiment.id,
        worker_name: "test_worker".to_string(),
      })
      .await
      .unwrap();
    service
      .reflect_experiment_results(update_experiment_request_factory(
        experiment.id,
        ExperimentStatus::Succeeded,
      ))
      .await
      .unwrap();
    // Act
    let result = service.rerun_experiment(experiment.id).await.unwrap();
    // Assert
    assert_eq!(result.status, ExperimentStatus::Waiting);
    assert!(result.completed_at.is_none());
    assert!(result.global_auc.is_none());
    let tasks = service.task_repository.find_all_tasks().await.unwrap();
    let experiment_tasks = tasks
      .iter()
      .filter(|task| task.experiment_id == experiment.id)
      .count();
    assert_eq!(experiment_tasks, 1);
    remove_test_tasks(&service.task_repository).await;
  }

  /// 待機中実験の再実行テスト
  #[sqlx::test]
  async fn test_rerun_from_waiting(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    let experiment = service
      .create_experiment(create_experiment_request_factory("test_experiment"))
      .await
      .unwrap();
    let tasks_before = service.task_repository.find_all_tasks().await.unwrap();
    let task_id_before = tasks_before
      .iter()
      .find(|task| task.experiment_id == experiment.id)
      .unwrap()
      .id;
    // Act
    let result = service.rerun_experiment(experiment.id).await.unwrap();
    // Assert
    assert_eq!(result.status, ExperimentStatus::Waiting);
    let tasks_after = service.task_repository.find_all_tasks().await.unwrap();
    let experiment_tasks = tasks_after
      .iter()
      .filter(|task| task.experiment_id == experiment.id)
      .collect::<Vec<_>>();
    assert_eq!(experiment_tasks.len(), 1);
    assert_ne!(experiment_tasks[0].id, task_id_before);
    remove_test_tasks(&service.task_repository).await;
  }

  /// page=0 で最終ページと同じ内容を返す
  #[sqlx::test]
  async fn test_get_experiments_page_zero_is_last_page(pool: sqlx::PgPool) {
    let service = setup_with_mock_task_repository(pool).await;
    for i in 0..3 {
      service
        .experiment_repository
        .create(create_experiment_request_factory(&format!(
          "page_zero_{}",
          i
        )))
        .await
        .unwrap();
    }
    let via_zero = service.get_experiments_page(0, 100).await.unwrap();
    let total = via_zero.total;
    let page_max =
      ExperimentService::<ExperimentRepository, MockTaskRepository>::experiments_page_max(
        total as u64,
        100,
      );
    let via_last = service
      .get_experiments_page(page_max as i32, 100)
      .await
      .unwrap();
    assert_eq!(via_zero.page, page_max as i32);
    assert_eq!(via_zero.items.len(), via_last.items.len());
    assert_eq!(
      via_zero.items.last().map(|m| m.id),
      via_last.items.last().map(|m| m.id)
    );
  }

  /// 総ページ超過は空 items
  #[sqlx::test]
  async fn test_get_experiments_page_beyond_max_is_empty(pool: sqlx::PgPool) {
    let service = setup_with_mock_task_repository(pool).await;
    service
      .experiment_repository
      .create(create_experiment_request_factory("beyond_max"))
      .await
      .unwrap();
    let result = service.get_experiments_page(99, 100).await.unwrap();
    assert_eq!(result.page, 99);
    assert!(result.items.is_empty());
    assert_eq!(result.total, 1);
  }

  /// page < 0 は 400 相当
  #[sqlx::test]
  async fn test_get_experiments_page_negative_page(pool: sqlx::PgPool) {
    let service = setup_with_mock_task_repository(pool).await;
    let result = service.get_experiments_page(-1, 100).await;
    assert!(matches!(result, Err(ServerError::InvalidPath(_))));
  }

  /// 存在しない実験の再実行テスト
  #[sqlx::test]
  async fn test_rerun_not_found(pool: sqlx::PgPool) {
    // Arrange
    let service = setup(pool).await;
    // Act
    let result = service.rerun_experiment(999_999).await;
    // Assert
    assert!(matches!(result, Err(ServerError::NotFound(_))));
  }
}
