# Changelog

## [0.9.3](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.9.2...v0.9.3) (2026-12-14)


### Features

* マイグレーション追加 ([419dc3a](https://github.com/GoldenPoisonedApple/MIAOS/commit/419dc3a9a3f7608e7879feb12dd08167cf68a2e9))
* 各適応率ごとの指標と総合指標を出力するように ([5f445b9](https://github.com/GoldenPoisonedApple/MIAOS/commit/5f445b972d93fffa111a061726d7a3b611a7e680))

## [0.9.2](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.9.1...v0.9.2) (2026-11-23)


### Features

* flat_svmの実装 ([8c7a8a2](https://github.com/GoldenPoisonedApple/MIAOS/commit/8c7a8a20561384c77d108ce7d06320cfba19c543))
* svm実装 ([72ecffa](https://github.com/GoldenPoisonedApple/MIAOS/commit/72ecffaee474f814237cfd547303ea87fb1516af))
* 適応割合ごとのroc図 ([a1d898d](https://github.com/GoldenPoisonedApple/MIAOS/commit/a1d898dcec5b143fdff2655cb137c9494032a109))


### Bug Fixes

* svmのrbfがなんかうまくいかなくなるやつ修正 ([44c37b9](https://github.com/GoldenPoisonedApple/MIAOS/commit/44c37b9c6e452fc7b158cdb8718ccdfe42951bb8))

## [0.9.1](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.9.0...v0.9.1) (2026-11-15)


### Features

* add scorer: lightGBM ([41c7053](https://github.com/GoldenPoisonedApple/MIAOS/commit/41c7053c7b77edf41ac1a7fa48ef8429f83b3502))
* IN側の適応割合グラデーションモード追加 ([2054ea4](https://github.com/GoldenPoisonedApple/MIAOS/commit/2054ea426ccd613f19a206acc2738745bf6d9d00))
* L1正規化モード追加 ([1574763](https://github.com/GoldenPoisonedApple/MIAOS/commit/157476353dc3ee63bb950faaf2838b454f12010c))
* shadow pair のバイオリンプロット追加 ([6f695d9](https://github.com/GoldenPoisonedApple/MIAOS/commit/6f695d949a5c7f34e093ce310de9ab7a45160eec))
* ターゲット単位のバイオリンプロット作成 ([61e50ca](https://github.com/GoldenPoisonedApple/MIAOS/commit/61e50ca179fcd95e190a257847616de303812ece))
* 分散を加味しないモードをlda系と汎化neural(z-scoreにしない)に追加 ([73d5578](https://github.com/GoldenPoisonedApple/MIAOS/commit/73d5578e1cbde75b4756039dd11212b37c52f46e))

## [0.9.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.8.0...v0.9.0) (2026-11-07)


### ⚠ BREAKING CHANGES

* ターゲットの0.0のモデルを12に変更

### Features

* all_scores廃止、lf_miaの結果のグラフ描画 ([40b2e8e](https://github.com/GoldenPoisonedApple/MIAOS/commit/40b2e8e4f60520206bfc82d7811e2e2d95b6bc0f))
* backup用のコマンド作成 ([6c0a9f8](https://github.com/GoldenPoisonedApple/MIAOS/commit/6c0a9f85c22af6260e273d176680074b3676a02a))
* ターゲットの0.0のモデルを12に変更 ([03b0d81](https://github.com/GoldenPoisonedApple/MIAOS/commit/03b0d812fec1ed34beee09b6a1aadac67d219eef))
* 平坦化LDAとガウス尤度比手法追加 ([6379b54](https://github.com/GoldenPoisonedApple/MIAOS/commit/6379b54d9d55b6f0a8ab6268696d81e3aa849420))
* 統計的アプローチの作成 ([c950eea](https://github.com/GoldenPoisonedApple/MIAOS/commit/c950eeaf7c58662debc358dd9a575c6058c8abe7))
* 過学習防止手法追加 ([5d1156e](https://github.com/GoldenPoisonedApple/MIAOS/commit/5d1156e35b51b9d14f555a084f2e9a9bb436f26f))

## [0.8.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.7.1...v0.8.0) (2026-10-18)


### ⚠ BREAKING CHANGES

* ページ送り実装

### Features

* input_gradient_scaled_importanceを±で見えるように ([1a524df](https://github.com/GoldenPoisonedApple/MIAOS/commit/1a524dff99fc66662031dc9d4c9d1b9855f76034))
* sessionStorage から復元したページ番号が、現在の total に対する最大ページを超えている場合の補正 ([af5a613](https://github.com/GoldenPoisonedApple/MIAOS/commit/af5a613a8c4ab639af2cbac20c43d713142e6067))
* ページ送り実装 ([780d439](https://github.com/GoldenPoisonedApple/MIAOS/commit/780d4398b30a03d548a3ab05382f91fd55805b66))


### Bug Fixes

* openapi ([6309678](https://github.com/GoldenPoisonedApple/MIAOS/commit/6309678c28e29d2276e7101236c0c8fa3a275025))
* エラー修正 ([05499fb](https://github.com/GoldenPoisonedApple/MIAOS/commit/05499fbba61592ef0760433500dc420689b90493))

## [0.7.1](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.7.0...v0.7.1) (2026-10-06)


### Features

* shadowが統計的な信号が出ているか検出処理 ([89a0216](https://github.com/GoldenPoisonedApple/MIAOS/commit/89a02163bcedf738d961e6722177a6767d3107f9))
* 予期しない場合エラー終了するように ([fee11b7](https://github.com/GoldenPoisonedApple/MIAOS/commit/fee11b7f9de5ef57e11e2d90ec99913a018cca4d))
* 透かしのターゲットへの反応度の出力 ([61c29b1](https://github.com/GoldenPoisonedApple/MIAOS/commit/61c29b162ecf99d1415395a37e4a1e921dad341b))

## [0.7.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.6.3...v0.7.0) (2026-10-03)


### ⚠ BREAKING CHANGES

* ターゲットの初期値固定

### Features

* attack_modelの学習度指標実装 ([2fee140](https://github.com/GoldenPoisonedApple/MIAOS/commit/2fee1403d9857f56c1ec9adee599387b676fe6ba))
* attack_modelの解析プロトタイプ ([e096c66](https://github.com/GoldenPoisonedApple/MIAOS/commit/e096c66af1f9d06fc3aa51eaa56acef33c929a12))
* 再実行API反映 ([0fbddde](https://github.com/GoldenPoisonedApple/MIAOS/commit/0fbddde049d0a215ec8f5dd9a9ac64b85bc509ef))
* 再実行API実装 ([1ddd6bc](https://github.com/GoldenPoisonedApple/MIAOS/commit/1ddd6bcd1430420b28e164a6cbf2d9a0ddcaba98))
* 再実行フロント実装 ([9f79719](https://github.com/GoldenPoisonedApple/MIAOS/commit/9f797195c4931c2f2423c9f7089e3d93f560804d))
* 攻撃モデルの解析実装 ([1430dea](https://github.com/GoldenPoisonedApple/MIAOS/commit/1430dea0fb1e9219352be70abfe0324e8db735b1))


### Bug Fixes

* rustcのバージョンアップに伴う修正 ([16a62a3](https://github.com/GoldenPoisonedApple/MIAOS/commit/16a62a39e45465a35e9b234d0294a9f065775855))
* ターゲットの初期値固定 ([5597f51](https://github.com/GoldenPoisonedApple/MIAOS/commit/5597f5191cc3d97e01226aeecd3f34210ceb1a64))
* バージョン変更に伴う更新 ([cc03e9a](https://github.com/GoldenPoisonedApple/MIAOS/commit/cc03e9a7df5b6ab371f59d5946f9ccfb8f2964d8))

## [0.6.3](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.6.2...v0.6.3) (2026-10-01)


### Features

* lf_mult系の手法を試用できるようにした ([401d6eb](https://github.com/GoldenPoisonedApple/MIAOS/commit/401d6ebf37096c4c4f7a105fbf0483ec2031a6b9))
* mult-lf-miaの実装 ([146d304](https://github.com/GoldenPoisonedApple/MIAOS/commit/146d304db637a244c68c875de2f8d63d1f6eb9e8))
* 攻撃モデル内部表現解析の試作 ([e91dedd](https://github.com/GoldenPoisonedApple/MIAOS/commit/e91deddeb04f771ec5b7ba8fcf4fffb978bc80c9))


### Bug Fixes

* タイムゾーン表記の互換性修正 ([984177d](https://github.com/GoldenPoisonedApple/MIAOS/commit/984177d2bc7eb460676148ae431fbaef23a0c2d2))
* 同じ実験をループしてしまう問題を修正 ([abe519f](https://github.com/GoldenPoisonedApple/MIAOS/commit/abe519fe4dd04c535651cdb9f5e938526173ac1e))

## [0.6.2](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.6.1...v0.6.2) (2026-09-25)


### Features

* ターゲットモデルを複数にした ([eeb01ee](https://github.com/GoldenPoisonedApple/MIAOS/commit/eeb01eecf3c4d55a45c6ed1b0d985a8d8783acb2))

## [0.6.1](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.6.0...v0.6.1) (2026-08-07)


### Bug Fixes

* lf_miaのバグ修正 ([c80d2f2](https://github.com/GoldenPoisonedApple/MIAOS/commit/c80d2f225ffc79fc3a7c59423c90f95604de46db))

## [0.6.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.5.2...v0.6.0) (2026-07-30)


### ⚠ BREAKING CHANGES

* online lira実装

### Features

* decoration大規模改修 ([5409c68](https://github.com/GoldenPoisonedApple/MIAOS/commit/5409c6882f718c4238006d643c40d455970c1ff8))
* LF_MIA実装完了 ([920dabe](https://github.com/GoldenPoisonedApple/MIAOS/commit/920dabe03067dee5c16de0fa5a98b26e4e58dba4))
* Local Feature MIAを追加 ([8645fe7](https://github.com/GoldenPoisonedApple/MIAOS/commit/8645fe7161ad296a654445eb6df3379287b5acbf))
* online lira実装 ([baa8fcb](https://github.com/GoldenPoisonedApple/MIAOS/commit/baa8fcb1c57ad8681622fd9f86e23c95f24ea358))
* OnlineLiRAの実装理解 ([f33a07f](https://github.com/GoldenPoisonedApple/MIAOS/commit/f33a07f323224c2e99a6e9877cd66cc077bb7e9b))
* onlineもsample表示対応 ([b6faad7](https://github.com/GoldenPoisonedApple/MIAOS/commit/b6faad7a0bab1d45bba5f270e44d6de03bbb584e))
* save_lira_artifacts 削除 ([0763502](https://github.com/GoldenPoisonedApple/MIAOS/commit/076350275f8d4a43aa6639a0c7545d119ed25840))
* サンプル画像における結果を出力するようにした ([da295b2](https://github.com/GoldenPoisonedApple/MIAOS/commit/da295b2071a8de3f6db9596d89beb3eaf4f63d3a))
* サンプル画像を4つ同時描画 ([55422f3](https://github.com/GoldenPoisonedApple/MIAOS/commit/55422f39f13f9aff3c40f01cf229af53b00984c9))
* テーブル内スクロール実装 ([66c9cc0](https://github.com/GoldenPoisonedApple/MIAOS/commit/66c9cc0ff31ffacd961f40785d3680a6be1da39e))
* 既存実験からのパラメータ複製作成を実現 ([d0f7dba](https://github.com/GoldenPoisonedApple/MIAOS/commit/d0f7dbad65095b0f88c2d1c114519c7cbb867d49))

## [0.5.2](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.5.1...v0.5.2) (2026-07-02)


### Features

* Add worker production build step to CI workflow with disk space cleanup ([0cb756c](https://github.com/GoldenPoisonedApple/MIAOS/commit/0cb756c7ab30b113e8fa8af317bcfef889c0c3f4))
* デコレータ大幅改善 ([aeba59a](https://github.com/GoldenPoisonedApple/MIAOS/commit/aeba59a1a9c85350717f86cd8778a026dd35feb8))
* デコレータ大幅改善 ([c06a438](https://github.com/GoldenPoisonedApple/MIAOS/commit/c06a438d5158abef2f16c76d2517849d7021e1f1))

## [0.5.1](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.5.0...v0.5.1) (2026-06-25)


### Features

* Add watermark key to experiment metrics in ExperimentList ([53b0884](https://github.com/GoldenPoisonedApple/MIAOS/commit/53b0884aa0e96dfcbf463ebbcb058c0ba6e43027))


### Bug Fixes

* fillterのenabledを先に評価 ([f0641e4](https://github.com/GoldenPoisonedApple/MIAOS/commit/f0641e4dede2407ffa455f4d4141c6857b7918a2))
* task viewでマイレンダー新しい参照で再帰的に再計算される現象を修正 ([498a0a4](https://github.com/GoldenPoisonedApple/MIAOS/commit/498a0a448b9cfb0c22f3dfa04e2f6ccd3c019221))
* エラー修正 ([dca0a35](https://github.com/GoldenPoisonedApple/MIAOS/commit/dca0a35ac38a26512734880a1c4bbfbaccaef1d9))

## [0.5.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.4.0...v0.5.0) (2026-06-25)


### ⚠ BREAKING CHANGES

* offline liraの手法が間違えて居たので修正

### Features

* [#27](https://github.com/GoldenPoisonedApple/MIAOS/issues/27) backend filterのdelete実装 ([f57975b](https://github.com/GoldenPoisonedApple/MIAOS/commit/f57975bc649e6918255c10eab36ca46b75a43645))
* [#30](https://github.com/GoldenPoisonedApple/MIAOS/issues/30) 画像をそのまま表示するように変更 ([4e7bf01](https://github.com/GoldenPoisonedApple/MIAOS/commit/4e7bf01de84e6d60dcf5e1ff72aea5ed91a2b4c7))
* frontendをフィルタ対応 ([ff18202](https://github.com/GoldenPoisonedApple/MIAOS/commit/ff18202c80f6d6197b6fb9f150c56c991db2ff0a))
* Json 変更に伴う変更(worker) ([905233b](https://github.com/GoldenPoisonedApple/MIAOS/commit/905233b4461aa65e2d48fd6d8b3a048f5afc8c2c))
* Json変更に伴う変更反映 ([4b14d5d](https://github.com/GoldenPoisonedApple/MIAOS/commit/4b14d5d9faae95c076afda15462d5aa3330f702c))
* liraの出力グラフ追加 ([8d5665c](https://github.com/GoldenPoisonedApple/MIAOS/commit/8d5665c240c2da4b23a6109124db80dbe2403cdd))
* offline liraの手法が間違えて居たので修正 ([95cd0ea](https://github.com/GoldenPoisonedApple/MIAOS/commit/95cd0ea6bfcb4e68bfa23c831b25575c2b3be1d4))
* test作成 ([9abef34](https://github.com/GoldenPoisonedApple/MIAOS/commit/9abef34dcc55cb537bfdd19be46182cf83ffd66c))
* watermarkを独立(backend) ([2bbb710](https://github.com/GoldenPoisonedApple/MIAOS/commit/2bbb710772c12be179a78d38e9ccdaec5146face))
* 数値データは右寄せに ([4e85bc3](https://github.com/GoldenPoisonedApple/MIAOS/commit/4e85bc38c93e49e1f74d74686f3cd89ba48db51b))
* 表示見やすいように ([ec94500](https://github.com/GoldenPoisonedApple/MIAOS/commit/ec94500aa0d8a4dc0ad4c004a61091f284d49861))
* 透かし単体検証実験追加 ([a078f37](https://github.com/GoldenPoisonedApple/MIAOS/commit/a078f373cec532d308478f1c34581eafcd423bef))


### Bug Fixes

* Watermarkのデフォルト値が拒否されていたのでOptionにして記載しないように変更 ([77abb0d](https://github.com/GoldenPoisonedApple/MIAOS/commit/77abb0de10b0f0cd669106acab2601feec87ce60))

## [0.4.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.3.0...v0.4.0) (2026-06-21)


### ⚠ BREAKING CHANGES

* frontendとworkerを対応

### Features

* backendのフィルタ対応 ([6ea0459](https://github.com/GoldenPoisonedApple/MIAOS/commit/6ea04599d9ac6357bbbfdef3bf05b48fae470922))
* celeryのworkerの状態確認コマンド追加 ([2597f5c](https://github.com/GoldenPoisonedApple/MIAOS/commit/2597f5ca764e4895c1f0035cee140921f66c05a3))
* frontendとworkerを対応 ([952ba40](https://github.com/GoldenPoisonedApple/MIAOS/commit/952ba40dd3c91dc794d08a6a4f1b85496aacd1c2))
* フィルタ ([3230a43](https://github.com/GoldenPoisonedApple/MIAOS/commit/3230a4378f0c0899e8d93c39519c6a036ff5ba16))

## [0.3.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.2.2...v0.3.0) (2026-06-18)


### ⚠ BREAKING CHANGES

* 共通ホームディレクトリ用の直列ジョブを追加

### Features

* 共通ホームディレクトリ用の直列ジョブを追加 ([7f3d8df](https://github.com/GoldenPoisonedApple/MIAOS/commit/7f3d8dfc34bacc5b37898d569bb11fc82c0d4c3b))

## [0.2.2](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.2.1...v0.2.2) (2026-06-18)


### Features

* デプロイを走らせる ([182ec55](https://github.com/GoldenPoisonedApple/MIAOS/commit/182ec552afa7116604049ae118afb29e5d4ace33))

## [0.2.1](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.2.0...v0.2.1) (2026-06-17)


### Features

* cd-buildのキャッシュ改善 ([7edb3a0](https://github.com/GoldenPoisonedApple/MIAOS/commit/7edb3a06614a1aa9c8bbd19c41c0e66e8d4f7fac))

## [0.2.0](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.1.3...v0.2.0) (2026-06-17)


### ⚠ BREAKING CHANGES

* 表示カラムの設定永続化with localStorage

### Features

* 表示カラムの設定永続化with localStorage ([fc7a129](https://github.com/GoldenPoisonedApple/MIAOS/commit/fc7a1295cfda5a98a13e8b7db152e20b575b147a))

## [0.1.3](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.1.2...v0.1.3) (2026-06-17)


### Features

* ワークフローのテスト用 ([8455945](https://github.com/GoldenPoisonedApple/MIAOS/commit/8455945de0f77a5ab9b25d721ddd86b7bbe06750))
* ワークフローのテスト用 ([f93cca3](https://github.com/GoldenPoisonedApple/MIAOS/commit/f93cca38d563d4e1f5183cc84e2e8c24275c54f0))

## [0.1.2](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.1.1...v0.1.2) (2026-06-17)


### Features

* cdの分離、releaseの一本化 ([fb3319e](https://github.com/GoldenPoisonedApple/MIAOS/commit/fb3319e380f2ff98d2e1552acd15dd75475d1ec5))
* PATを使用してworkflowを起動するように変更 ([33142ba](https://github.com/GoldenPoisonedApple/MIAOS/commit/33142baa57ac95e8eb3532b32b8035a5af8d45da))
* releaseの時のみcdが走るように変更 ([0a4ce24](https://github.com/GoldenPoisonedApple/MIAOS/commit/0a4ce24b49e15bc9cbd5382a50a4400032a6fcdb))


### Bug Fixes

* cacheの保存をpermissionの問題で弾かれている問題を解消 ([3ff0c27](https://github.com/GoldenPoisonedApple/MIAOS/commit/3ff0c27e9ce609dcbe22adc20fdff9305035fab2))
* deployのタグ指定をShort SHAに変更 ([c1a54c5](https://github.com/GoldenPoisonedApple/MIAOS/commit/c1a54c525379ea4b0d8b73ec08ff2f234650540c))
* schema/openapi.jsonの変更によるビルド廃止 ([a76a477](https://github.com/GoldenPoisonedApple/MIAOS/commit/a76a477a65362601e24275f9b653e1e4071b3834))
* スペース2に修正 ([4d0e998](https://github.com/GoldenPoisonedApple/MIAOS/commit/4d0e998254553df2aaf077fba48737e8ece07f02))

## [0.1.1](https://github.com/GoldenPoisonedApple/MIAOS/compare/v0.1.0...v0.1.1) (2026-06-16)


### Features

* add release-please ([d53bb73](https://github.com/GoldenPoisonedApple/MIAOS/commit/d53bb73e002dd92f3994df8f3609f633ec5948fe))
* ciのキャッシュを強く ([ede7957](https://github.com/GoldenPoisonedApple/MIAOS/commit/ede7957a05d0b4814957c63fa2028d2674f3dfe7))

## Changelog
