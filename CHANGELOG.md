# CHANGELOG

<!-- version list -->

## v0.46.2 (2027-01-01)

### Bug Fixes

- **qbittorrent**: Retry seeder lookups before alerting on cleanup failure
  ([#391](https://github.com/worganisation/home-assistant-appdaemon/pull/391),
  [`df1d44d`](https://github.com/worganisation/home-assistant-appdaemon/commit/df1d44d9d68cb43d5a9948831e3f2e5b760dcf8e))


## v0.46.1 (2027-01-01)

### Bug Fixes

- Dismiss matching reminders when a habit is completed
  ([#390](https://github.com/worganisation/home-assistant-appdaemon/pull/390),
  [`d1074c2`](https://github.com/worganisation/home-assistant-appdaemon/commit/d1074c228b6aca417f12068fa19a217b912f9bc0))


## v0.46.0 (2026-12-31)

### Features

- Enable automatic habit completion from Home Assistant templates
  ([#381](https://github.com/worganisation/home-assistant-appdaemon/pull/381),
  [`62330be`](https://github.com/worganisation/home-assistant-appdaemon/commit/62330be0fa4e095e866301889a44d5df958e7ac9))


## v0.45.1 (2026-12-30)

### Bug Fixes

- Retry rejected habit reminders and keep fallbacks playful
  ([#389](https://github.com/worganisation/home-assistant-appdaemon/pull/389),
  [`2e8b674`](https://github.com/worganisation/home-assistant-appdaemon/commit/2e8b674176e15d8639c709120f932fc885d62acc))


## v0.45.0 (2026-12-30)

### Features

- Add contextual habit reminders and smart snoozes
  ([#388](https://github.com/worganisation/home-assistant-appdaemon/pull/388),
  [`832c830`](https://github.com/worganisation/home-assistant-appdaemon/commit/832c830c33aa488b47137368666524d0243a2c2d))


## v0.44.1 (2026-12-30)

### Bug Fixes

- Restore Home Assistant version and Lovelace pull requests
  ([#387](https://github.com/worganisation/home-assistant-appdaemon/pull/387),
  [`73ce9b1`](https://github.com/worganisation/home-assistant-appdaemon/commit/73ce9b1338ee06002d577cbf6665048d6ef5dd6c))


## v0.44.0 (2026-12-29)

### Features

- Generate original habit reminders with Qwen
  ([#386](https://github.com/worganisation/home-assistant-appdaemon/pull/386),
  [`68ca9bd`](https://github.com/worganisation/home-assistant-appdaemon/commit/68ca9bd87a28583f2d0a099d8c3eaecb004f6eeb))


## v0.43.0 (2026-12-29)

### Chores

- Sync shared configuration from github-config-files 0.14.7
  ([#377](https://github.com/worganisation/home-assistant-appdaemon/pull/377),
  [`16a4b2d`](https://github.com/worganisation/home-assistant-appdaemon/commit/16a4b2d2a0a6e7824377a8846b16fafb97802253))

- **deps**: Update astral-sh/setup-uv action to v10.4.2
  ([#378](https://github.com/worganisation/home-assistant-appdaemon/pull/378),
  [`3bb03ca`](https://github.com/worganisation/home-assistant-appdaemon/commit/3bb03ca7d5aef8b0972f96695342216497905711))

- **deps**: Update dependency appdaemon to v4.6.0
  ([#383](https://github.com/worganisation/home-assistant-appdaemon/pull/383),
  [`fc4e2b2`](https://github.com/worganisation/home-assistant-appdaemon/commit/fc4e2b262c3e40eb492c3dd1598c041c26be1d87))

### Features

- Discover Zigbee plant probes and add per-pot moisture scales
  ([#380](https://github.com/worganisation/home-assistant-appdaemon/pull/380),
  [`731a85c`](https://github.com/worganisation/home-assistant-appdaemon/commit/731a85c427a7f1f6f4dc9e9fde737f4de00ba966))

- Fall back to idle seeders during upload grace
  ([#384](https://github.com/worganisation/home-assistant-appdaemon/pull/384),
  [`7da8c4c`](https://github.com/worganisation/home-assistant-appdaemon/commit/7da8c4c390e0c3ef2c5db2c2550b8c005064448a))

- Give habit reminders personality and flag streaks at risk
  ([#385](https://github.com/worganisation/home-assistant-appdaemon/pull/385),
  [`291455f`](https://github.com/worganisation/home-assistant-appdaemon/commit/291455fc3feca11d4e9497aa73b9307a4f2f3994))


## v0.42.2 (2026-12-02)

### Chores

- Remove Cursor usage monitoring
  ([#372](https://github.com/worganisation/home-assistant-appdaemon/pull/372),
  [`7be4830`](https://github.com/worganisation/home-assistant-appdaemon/commit/7be4830b9b1e0ae2003fcac342f05a95f2d65f00))

- Sync shared configuration from github-config-files 0.14.6
  ([#375](https://github.com/worganisation/home-assistant-appdaemon/pull/375),
  [`070123c`](https://github.com/worganisation/home-assistant-appdaemon/commit/070123cecd32717056b72db1fd4c615eed8b1188))

- **deps**: Update astral-sh/setup-uv action to v10.4.1
  ([#376](https://github.com/worganisation/home-assistant-appdaemon/pull/376),
  [`435003a`](https://github.com/worganisation/home-assistant-appdaemon/commit/435003a5efedaa6acddb13adaa5fd95bfc5e11a0))

- **sync**: Pin github-config-files workflows to 0.14.0
  ([#370](https://github.com/worganisation/home-assistant-appdaemon/pull/370),
  [`4965e32`](https://github.com/worganisation/home-assistant-appdaemon/commit/4965e323461ab4d5bdd928f66b9f0287753b0130))

- **sync**: Pin github-config-files workflows to 0.14.2
  ([#373](https://github.com/worganisation/home-assistant-appdaemon/pull/373),
  [`a87860c`](https://github.com/worganisation/home-assistant-appdaemon/commit/a87860c441054c8f120c060f9983373f7bfc9ff7))

- **sync**: Pin github-config-files workflows to 0.14.4
  ([#374](https://github.com/worganisation/home-assistant-appdaemon/pull/374),
  [`6f4c109`](https://github.com/worganisation/home-assistant-appdaemon/commit/6f4c1096b9c148e3d835dccbeef9787f33153d32))


## v0.42.1 (2026-11-27)

### Bug Fixes

- **mam**: Dismiss resolved phone alerts quietly
  ([#369](https://github.com/worganisation/home-assistant-appdaemon/pull/369),
  [`d86607f`](https://github.com/worganisation/home-assistant-appdaemon/commit/d86607f0b52e76cd78571886835d58fc8a99426d))

### Chores

- **sync**: Pin github-config-files workflows to 0.12.2
  ([#366](https://github.com/worganisation/home-assistant-appdaemon/pull/366),
  [`6025676`](https://github.com/worganisation/home-assistant-appdaemon/commit/6025676b0f38b90eca8527f99f6b3246fecbb168))

- **sync**: Pin github-config-files workflows to 0.13.0
  ([#367](https://github.com/worganisation/home-assistant-appdaemon/pull/367),
  [`fa3f114`](https://github.com/worganisation/home-assistant-appdaemon/commit/fa3f1143eaf3f44fd377b55e8c5ab8c96740627d))

- **sync**: Pin github-config-files workflows to 0.13.2
  ([#368](https://github.com/worganisation/home-assistant-appdaemon/pull/368),
  [`2bab8c9`](https://github.com/worganisation/home-assistant-appdaemon/commit/2bab8c9d4647de2b8de6945ee08df5a52fe3418d))


## v0.42.0 (2026-11-25)

### Chores

- **sync**: Pin github-config-files workflows to 0.12.0
  ([#365](https://github.com/worganisation/home-assistant-appdaemon/pull/365),
  [`a59cc09`](https://github.com/worganisation/home-assistant-appdaemon/commit/a59cc093d2bd068417f0f416580903bd74f4c826))

### Features

- Report release checkout results to Home Assistant
  ([#364](https://github.com/worganisation/home-assistant-appdaemon/pull/364),
  [`f2f0399`](https://github.com/worganisation/home-assistant-appdaemon/commit/f2f039914d457942cb453badf2f9dcaedeeb5f93))


## v0.41.0 (2026-11-24)

### Build System

- **deps**: Bump requests
  ([#363](https://github.com/worganisation/home-assistant-appdaemon/pull/363),
  [`b3c31b5`](https://github.com/worganisation/home-assistant-appdaemon/commit/b3c31b506790864b58b3067cb6337d8d4193fe1c))

### Chores

- Sync GCF 0.11.1 workflows
  ([#353](https://github.com/worganisation/home-assistant-appdaemon/pull/353),
  [`e3d53f3`](https://github.com/worganisation/home-assistant-appdaemon/commit/e3d53f3ed282248d1a703a1df4f16a738705014c))

- **deps**: Update astral-sh/setup-uv action to v10.4.0
  ([#357](https://github.com/worganisation/home-assistant-appdaemon/pull/357),
  [`5355f74`](https://github.com/worganisation/home-assistant-appdaemon/commit/5355f743ce68fdcdfae71561a2d628c6d8163dd3))

- **deps**: Update dependency aiohttp to v3.14.4 [security]
  ([#359](https://github.com/worganisation/home-assistant-appdaemon/pull/359),
  [`6e80cd0`](https://github.com/worganisation/home-assistant-appdaemon/commit/6e80cd0d1fb17396be0840b7f69843c95187d1b3))

- **deps**: Update dependency appdaemon to v4.5.16
  ([#351](https://github.com/worganisation/home-assistant-appdaemon/pull/351),
  [`11d1604`](https://github.com/worganisation/home-assistant-appdaemon/commit/11d160473ceeebb823935d695148b146d995fc8f))

- **deps**: Update dependency python-socketio to v5.16.2 [security]
  ([#360](https://github.com/worganisation/home-assistant-appdaemon/pull/360),
  [`e66b80b`](https://github.com/worganisation/home-assistant-appdaemon/commit/e66b80b2860683a9a33c784b32d5fcdc5bc0065f))

- **deps**: Update dependency requests to v2.33.0 [security]
  ([#361](https://github.com/worganisation/home-assistant-appdaemon/pull/361),
  [`5ff588f`](https://github.com/worganisation/home-assistant-appdaemon/commit/5ff588f7e4f07d76405cdbac50f417533100c795))

### Features

- **qbittorrent**: Include share ratio in deletion notifications
  ([#358](https://github.com/worganisation/home-assistant-appdaemon/pull/358),
  [`1b2b405`](https://github.com/worganisation/home-assistant-appdaemon/commit/1b2b405a84656819124ec1c632845f7105ea899f))


## v0.40.2 (2026-11-22)

### Bug Fixes

- **statistics**: Finish shutdown when AppDaemon consumes cancellation
  ([#356](https://github.com/worganisation/home-assistant-appdaemon/pull/356),
  [`5490f48`](https://github.com/worganisation/home-assistant-appdaemon/commit/5490f480bae23404120794083e8b111ca6025b65))


## v0.40.1 (2026-11-22)

### Bug Fixes

- **qbittorrent**: Track upload-history changes for app reload
  ([#355](https://github.com/worganisation/home-assistant-appdaemon/pull/355),
  [`f4997aa`](https://github.com/worganisation/home-assistant-appdaemon/commit/f4997aa8c046909a1ba06bdbd5b39ec2fd39e472))


## v0.40.0 (2026-11-22)

### Bug Fixes

- **qbittorrent**: Preserve cleanup history across outages
  ([#354](https://github.com/worganisation/home-assistant-appdaemon/pull/354),
  [`bbefc9a`](https://github.com/worganisation/home-assistant-appdaemon/commit/bbefc9a46eba85fd6924def2f3be1b91624e70bc))

### Features

- **statistics**: Manage native statistics helpers from entity labels
  ([#352](https://github.com/worganisation/home-assistant-appdaemon/pull/352),
  [`64d81ca`](https://github.com/worganisation/home-assistant-appdaemon/commit/64d81ca37272f3ef1f751c470d6d847613172c5b))


## v0.39.1 (2026-11-11)

### Bug Fixes

- Handle SLC login selection and maintenance status
  ([#350](https://github.com/worganisation/home-assistant-appdaemon/pull/350),
  [`3591060`](https://github.com/worganisation/home-assistant-appdaemon/commit/3591060ef53b037e5c6bfb38b408c03ed7ccca6e))


## v0.39.0 (2026-11-08)

### Features

- Retain productive torrents with persistent upload history
  ([#349](https://github.com/worganisation/home-assistant-appdaemon/pull/349),
  [`9dba728`](https://github.com/worganisation/home-assistant-appdaemon/commit/9dba72823317c5faa64284b3fea26eee0ed85a3c))


## v0.38.3 (2026-10-29)

### Bug Fixes

- Target transferred Home Assistant repository in committers
  ([#348](https://github.com/worganisation/home-assistant-appdaemon/pull/348),
  [`79c8872`](https://github.com/worganisation/home-assistant-appdaemon/commit/79c8872635832f0e66fc0d852c9391280e099c35))


## v0.38.2 (2026-10-27)

### Bug Fixes

- **mam**: Recover authentication and use tracker statistics
  ([`37b6a96`](https://github.com/worganisation/home-assistant-appdaemon/commit/37b6a96d345e4a751be2b92ca993827619ddb383))


## v0.38.1 (2026-10-23)

### Build System

- **deps**: Bump the uv-security-dependencies group across 1 directory with 3 updates
  ([#343](https://github.com/worganisation/home-assistant-appdaemon/pull/343),
  [`32dee81`](https://github.com/worganisation/home-assistant-appdaemon/commit/32dee814bcd1f3c7a207756400efeef7fdb2daaf))

### Chores

- Standardise semantic-release defaults
  ([#340](https://github.com/worganisation/home-assistant-appdaemon/pull/340),
  [`8916dae`](https://github.com/worganisation/home-assistant-appdaemon/commit/8916dae1503ff771cf176edc445976ab820b35e5))

### Refactoring

- Move commute decisions into AppDaemon
  ([#342](https://github.com/worganisation/home-assistant-appdaemon/pull/342),
  [`89bda63`](https://github.com/worganisation/home-assistant-appdaemon/commit/89bda630146f7d006d9cce813d39ad30563ae65e))


## v0.38.0 (2026-10-18)

### Features

- Publish dated habit and mood diary sources
  ([#339](https://github.com/worganisation/home-assistant-appdaemon/pull/339),
  [`2742d26`](https://github.com/worganisation/home-assistant-appdaemon/commit/2742d2683e4d463056b26963aa2de8d8de4df5bd))


## v0.37.1 (2026-10-17)

### Bug Fixes

- Mark Codex available resets as numeric measurements
  ([#337](https://github.com/worganisation/home-assistant-appdaemon/pull/337),
  [`d494d89`](https://github.com/worganisation/home-assistant-appdaemon/commit/d494d89c8f53f214503cad8e312cfb75a04ede8e))

- **cursor**: Stop MQTT publishing during app shutdown
  ([#338](https://github.com/worganisation/home-assistant-appdaemon/pull/338),
  [`1e19428`](https://github.com/worganisation/home-assistant-appdaemon/commit/1e194289722d6e33f7358936cecb6a79958b4b26))

### Chores

- Remove legacy AutoSaver app
  ([#336](https://github.com/worganisation/home-assistant-appdaemon/pull/336),
  [`a26c468`](https://github.com/worganisation/home-assistant-appdaemon/commit/a26c46840d7228b61a024067e8e2006adf01aa80))

- **deps**: Align Python with AppDaemon 3.13
  ([#333](https://github.com/worganisation/home-assistant-appdaemon/pull/333),
  [`fc11d37`](https://github.com/worganisation/home-assistant-appdaemon/commit/fc11d37a6c98e9896d8cabcd82004658fd55edbf))


## v0.37.0 (2026-10-12)

### Features

- **codex**: Track reset period progress alongside usage
  ([#335](https://github.com/worganisation/home-assistant-appdaemon/pull/335),
  [`4f4042a`](https://github.com/worganisation/home-assistant-appdaemon/commit/4f4042a7dc150dd611ac2f042be0cc6b873e5b13))


## v0.36.1 (2026-10-12)

### Bug Fixes

- **codex**: Make usage dashboard readings easier to scan
  ([#334](https://github.com/worganisation/home-assistant-appdaemon/pull/334),
  [`927ffd9`](https://github.com/worganisation/home-assistant-appdaemon/commit/927ffd9337f7209a10445266b17a4640cab87626))


## v0.36.0 (2026-10-12)

### Bug Fixes

- **slc**: Preserve readings and alert only on actionable failures
  ([#332](https://github.com/worganisation/home-assistant-appdaemon/pull/332),
  [`f35392e`](https://github.com/worganisation/home-assistant-appdaemon/commit/f35392edf1b892392aa6d7344cbe52cb98dac4a2))

### Build System

- **deps**: Bump the uv-security-dependencies group across 1 directory with 3 updates
  ([#330](https://github.com/worganisation/home-assistant-appdaemon/pull/330),
  [`bbb7182`](https://github.com/worganisation/home-assistant-appdaemon/commit/bbb71820a38e96f6b0f96d928ecfb259d875368e))

### Features

- **codex**: Monitor account usage through AppDaemon
  ([#331](https://github.com/worganisation/home-assistant-appdaemon/pull/331),
  [`38683d6`](https://github.com/worganisation/home-assistant-appdaemon/commit/38683d64a3884e2fc2d1d837797d043f40a98350))


## v0.35.1 (2026-10-06)

### Bug Fixes

- **habit**: Count down end-of-day notifications to midnight
  ([#329](https://github.com/worganisation/home-assistant-appdaemon/pull/329),
  [`4ab2add`](https://github.com/worganisation/home-assistant-appdaemon/commit/4ab2addc893edd074506d874ac3682a88a5d8e9c))

### Build System

- **deps**: Bump pyjwt from 2.13.0 to 2.15.0 in the uv-security-dependencies group across 1
  directory ([#327](https://github.com/worganisation/home-assistant-appdaemon/pull/327),
  [`30f5526`](https://github.com/worganisation/home-assistant-appdaemon/commit/30f552658bb94e3883846f552d2d11b71620eacf))

### Chores

- **deps**: Update dependency gitpython to v3.1.62 [security]
  ([#328](https://github.com/worganisation/home-assistant-appdaemon/pull/328),
  [`d776350`](https://github.com/worganisation/home-assistant-appdaemon/commit/d776350d3eef37add7734bc584ba5c6aa683a8e1))


## v0.35.0 (2026-09-29)

### Features

- **pro-breeze**: Add MQTT polling switch
  ([#326](https://github.com/worganisation/home-assistant-appdaemon/pull/326),
  [`be2aa44`](https://github.com/worganisation/home-assistant-appdaemon/commit/be2aa44b8f40cc4139649b8a63c4d07316c2191e))


## v0.34.0 (2026-09-28)

### Chores

- 🔄 synced file(s) with worganisation/github-config-files
  ([#324](https://github.com/worganisation/home-assistant-appdaemon/pull/324),
  [`09e074a`](https://github.com/worganisation/home-assistant-appdaemon/commit/09e074ae84d2f512658be6eafa575c8edb21ca9f))

### Features

- **qbittorrent**: Add storage cleanup auto mode
  ([#325](https://github.com/worganisation/home-assistant-appdaemon/pull/325),
  [`5cba08e`](https://github.com/worganisation/home-assistant-appdaemon/commit/5cba08e94dfe838c0d109e83762fd02650592b6d))


## v0.33.1 (2026-09-24)

### Bug Fixes

- **mam**: Notify immediately when account sessions fail
  ([#323](https://github.com/worganisation/home-assistant-appdaemon/pull/323),
  [`7c91376`](https://github.com/worganisation/home-assistant-appdaemon/commit/7c91376f9e4a2569174ff58caf03df9872dd7a09))


## v0.33.0 (2026-09-24)

### Bug Fixes

- **ci**: Pin semantic release to reachable workflow commit
  ([#322](https://github.com/worganisation/home-assistant-appdaemon/pull/322),
  [`e2b2338`](https://github.com/worganisation/home-assistant-appdaemon/commit/e2b2338313b7736f3e3848540668aa3493172e93))

- **cursor**: Handle empty usage periods
  ([#315](https://github.com/worganisation/home-assistant-appdaemon/pull/315),
  [`5c72896`](https://github.com/worganisation/home-assistant-appdaemon/commit/5c72896942f439e12c686f7a5e61196e7014a022))

- **pro-breeze**: Preserve device health across MQTT reconnects
  ([#316](https://github.com/worganisation/home-assistant-appdaemon/pull/316),
  [`3dd6106`](https://github.com/worganisation/home-assistant-appdaemon/commit/3dd61063087a1dc3b9c87e6068a669f7af4e987e))

- **truelayer**: Use current balance for credit cards
  ([#321](https://github.com/worganisation/home-assistant-appdaemon/pull/321),
  [`a086c0d`](https://github.com/worganisation/home-assistant-appdaemon/commit/a086c0d388a9b5e362934558010756813f5a73e6))

### Build System

- **deps**: Bump httpx2 ([#314](https://github.com/worganisation/home-assistant-appdaemon/pull/314),
  [`85cbcad`](https://github.com/worganisation/home-assistant-appdaemon/commit/85cbcade1d1ba5e7bd0912dc40214b358b9ed3f2))

- **deps**: Bump the uv-dependencies group with 5 updates
  ([#313](https://github.com/worganisation/home-assistant-appdaemon/pull/313),
  [`86f6ead`](https://github.com/worganisation/home-assistant-appdaemon/commit/86f6ead1fd2fef6d8444d507baed8e93b9b614d0))

### Chores

- **deps**: Configure Renovate updates
  ([#318](https://github.com/worganisation/home-assistant-appdaemon/pull/318),
  [`de358ac`](https://github.com/worganisation/home-assistant-appdaemon/commit/de358ac349900161699bc431a5bc6409a3c1b03d))

- **sync**: Pin github-config-files workflows to 0.8.6
  ([#310](https://github.com/worganisation/home-assistant-appdaemon/pull/310),
  [`e7dac7d`](https://github.com/worganisation/home-assistant-appdaemon/commit/e7dac7deeebc97b4db4ce0c4d13ecdd938f20261))

- **sync**: Pin github-config-files workflows to 0.8.7
  ([#311](https://github.com/worganisation/home-assistant-appdaemon/pull/311),
  [`bfc5d4c`](https://github.com/worganisation/home-assistant-appdaemon/commit/bfc5d4c773c54764a67258ea22bfbf4f7ec5b464))

### Features

- Add persistent AI repair catalogue
  ([#312](https://github.com/worganisation/home-assistant-appdaemon/pull/312),
  [`c7233ef`](https://github.com/worganisation/home-assistant-appdaemon/commit/c7233ef1b6044e70b6c4474cdb45198fb1b07683))

- **ci**: Require manually invoked semantic releases
  ([#319](https://github.com/worganisation/home-assistant-appdaemon/pull/319),
  [`abd0fc9`](https://github.com/worganisation/home-assistant-appdaemon/commit/abd0fc9e46d45fe01acbaef62a6d8169cb07753e))

- **mam**: Monitor account credit and torrent seeding risks
  ([#317](https://github.com/worganisation/home-assistant-appdaemon/pull/317),
  [`ea52666`](https://github.com/worganisation/home-assistant-appdaemon/commit/ea52666932fbdc4cfec43f74bbfaae301d627682))

- **mood**: Add receptivity-aware prompt groundwork
  ([#309](https://github.com/worganisation/home-assistant-appdaemon/pull/309),
  [`a8546cf`](https://github.com/worganisation/home-assistant-appdaemon/commit/a8546cf69bb39fdc4c0896f5675a9ff26fbdead3))


## v0.32.2 (2026-09-01)

### Bug Fixes

- Allow context prompts before first mood check-in
  ([#308](https://github.com/worganisation/home-assistant-appdaemon/pull/308),
  [`5b249c3`](https://github.com/worganisation/home-assistant-appdaemon/commit/5b249c3ab3d3b0b51f622be17e4fa0f74bace30b))


## v0.32.1 (2026-09-01)

### Bug Fixes

- Allow context prompts before first mood check-in
  ([#307](https://github.com/worganisation/home-assistant-appdaemon/pull/307),
  [`4697a18`](https://github.com/worganisation/home-assistant-appdaemon/commit/4697a186a58f2673ab507c81feda4bc306c8b9f6))

- **cursor**: Remove invalid monetary state classes
  ([#304](https://github.com/worganisation/home-assistant-appdaemon/pull/304),
  [`08e63fb`](https://github.com/worganisation/home-assistant-appdaemon/commit/08e63fb9dba0594ee2a6a4d873918fd64f7d63f2))

### Chores

- **sync**: Pin github-config-files workflows to 0.8.2
  ([#305](https://github.com/worganisation/home-assistant-appdaemon/pull/305),
  [`c5045ba`](https://github.com/worganisation/home-assistant-appdaemon/commit/c5045ba86d5a93128e442a89503c59e2ec71a170))

- **sync**: Pin github-config-files workflows to 0.8.4
  ([#306](https://github.com/worganisation/home-assistant-appdaemon/pull/306),
  [`3b0d3fa`](https://github.com/worganisation/home-assistant-appdaemon/commit/3b0d3fa413867b8dac7f7019b442d8a30dcf6e06))


## v0.32.0 (2026-09-01)

### Bug Fixes

- **ci**: Install app type-check dependencies
  ([#302](https://github.com/worganisation/home-assistant-appdaemon/pull/302),
  [`aaeee7f`](https://github.com/worganisation/home-assistant-appdaemon/commit/aaeee7f17d38e37e2454de65b8ab24673b49caac))

- **habits**: Preserve mood history in schema v4
  ([#303](https://github.com/worganisation/home-assistant-appdaemon/pull/303),
  [`5ad4d95`](https://github.com/worganisation/home-assistant-appdaemon/commit/5ad4d95760a28bdad8a58bee16e51fee696fffab))

### Features

- Add conditional requirements for habits
  ([#292](https://github.com/worganisation/home-assistant-appdaemon/pull/292),
  [`8661e0b`](https://github.com/worganisation/home-assistant-appdaemon/commit/8661e0b9ef828d6077d773da2449f98686b75730))

- Enhance mood tracking with new features
  ([#291](https://github.com/worganisation/home-assistant-appdaemon/pull/291),
  [`a269a6f`](https://github.com/worganisation/home-assistant-appdaemon/commit/a269a6f9f0ee47bd26056254b1746e2bb1ff0fb1))

- **cursor**: Enable multi-account support for usage monitoring
  ([#282](https://github.com/worganisation/home-assistant-appdaemon/pull/282),
  [`29a0c2f`](https://github.com/worganisation/home-assistant-appdaemon/commit/29a0c2fc55bcde6007e6755883b0569b32710241))


## v0.31.0 (2026-08-31)

### Bug Fixes

- Notify on qBittorrent cleanup threshold changes
  ([#300](https://github.com/worganisation/home-assistant-appdaemon/pull/300),
  [`332af47`](https://github.com/worganisation/home-assistant-appdaemon/commit/332af474d95590c2d70fb1110089ef067aabe767))

### Chores

- **sync**: Pin github-config-files workflows to 0.7.4
  ([#298](https://github.com/worganisation/home-assistant-appdaemon/pull/298),
  [`ce13b14`](https://github.com/worganisation/home-assistant-appdaemon/commit/ce13b14119ad9cedf146ce5c14453aaac85dc21c))

### Features

- Add end-of-day habit reminders
  ([#297](https://github.com/worganisation/home-assistant-appdaemon/pull/297),
  [`f13cb6a`](https://github.com/worganisation/home-assistant-appdaemon/commit/f13cb6a55b559b4929965c9bb008bb5770a30312))


## v0.30.0 (2026-08-20)

### Bug Fixes

- Remove unused tempo update functionality
  ([#293](https://github.com/worgarside/home-assistant-appdaemon/pull/293),
  [`44fcf19`](https://github.com/worgarside/home-assistant-appdaemon/commit/44fcf19bce708a9f96806c8ddd0d1e71b636cba4))

- Restart errored torrents after storage cleanup
  ([#296](https://github.com/worgarside/home-assistant-appdaemon/pull/296),
  [`a0e6cf3`](https://github.com/worgarside/home-assistant-appdaemon/commit/a0e6cf397bf7ad3fc6d23fdddb72b6b1119a66cd))

### Build System

- **deps**: Bump gitpython from 3.1.57 to 3.1.58
  ([#289](https://github.com/worgarside/home-assistant-appdaemon/pull/289),
  [`83d61b4`](https://github.com/worgarside/home-assistant-appdaemon/commit/83d61b44260d0960309f2e474fa861f2700e8c9a))

### Chores

- Configure semantic release remote options
  ([`3938a01`](https://github.com/worgarside/home-assistant-appdaemon/commit/3938a0167ac4ea4d0dfe9be4941c4d4a7a2d43e5))

- **sync**: Pin github-config-files workflows to 0.5.3
  ([#288](https://github.com/worgarside/home-assistant-appdaemon/pull/288),
  [`1f9b4f7`](https://github.com/worgarside/home-assistant-appdaemon/commit/1f9b4f75ff33092361bdd66f4dd6433f0b320803))

- **sync**: Pin github-config-files workflows to 0.5.4
  ([#295](https://github.com/worgarside/home-assistant-appdaemon/pull/295),
  [`654c48b`](https://github.com/worgarside/home-assistant-appdaemon/commit/654c48b88192d30da8016235b3c10cb9a7e1303e))

### Continuous Integration

- Migrate to prek ([#290](https://github.com/worgarside/home-assistant-appdaemon/pull/290),
  [`17f8e25`](https://github.com/worgarside/home-assistant-appdaemon/commit/17f8e250734355815666b78ac5511654d6620cd9))

### Features

- Add qbt storage cleanup integration
  ([#294](https://github.com/worgarside/home-assistant-appdaemon/pull/294),
  [`a58fe57`](https://github.com/worgarside/home-assistant-appdaemon/commit/a58fe573a2846253fec1f02f3c45c99f21105b19))


## v0.29.1 (2026-08-07)

### Bug Fixes

- Improve Monzo OAuth error handling
  ([#285](https://github.com/worgarside/home-assistant-appdaemon/pull/285),
  [`a23ebef`](https://github.com/worgarside/home-assistant-appdaemon/commit/a23ebef4a06aca6c555e64b2bc70d025e9fdf465))

### Build System

- **deps**: Bump cryptography from 49.0.0 to 50.0.0
  ([#284](https://github.com/worgarside/home-assistant-appdaemon/pull/284),
  [`a439420`](https://github.com/worgarside/home-assistant-appdaemon/commit/a439420d7cf941fff32f894377b7e87b0d1cc1a4))

- **deps**: Bump gitpython from 3.1.54 to 3.1.57
  ([#283](https://github.com/worgarside/home-assistant-appdaemon/pull/283),
  [`2f5ddc7`](https://github.com/worgarside/home-assistant-appdaemon/commit/2f5ddc7ce94bf4d9575b60db369642276dbd490d))


## v0.29.0 (2026-08-02)

### Features

- Improve Monzo auth flow and db transactions
  ([#281](https://github.com/worgarside/home-assistant-appdaemon/pull/281),
  [`350c06f`](https://github.com/worgarside/home-assistant-appdaemon/commit/350c06fedb2b62007bc3350abdcf3b34e5379f43))


## v0.28.0 (2026-08-02)

### Bug Fixes

- Handle missing credentials gracefully
  ([#278](https://github.com/worgarside/home-assistant-appdaemon/pull/278),
  [`ddd38ce`](https://github.com/worgarside/home-assistant-appdaemon/commit/ddd38ce47898bd722d2a3677be4d5de130803b3f))

### Features

- Add streak to habit notifications
  ([#280](https://github.com/worgarside/home-assistant-appdaemon/pull/280),
  [`6276218`](https://github.com/worgarside/home-assistant-appdaemon/commit/62762189d530ae63cc9bb05e20925934a747eca4))

- Implement OAuth broker for improved authorization
  ([#279](https://github.com/worgarside/home-assistant-appdaemon/pull/279),
  [`13612b8`](https://github.com/worgarside/home-assistant-appdaemon/commit/13612b8ff6ceb110a18266beb41c0e0697ecca66))


## v0.27.1 (2026-08-01)

### Bug Fixes

- Secure token storage for persistence
  ([#277](https://github.com/worgarside/home-assistant-appdaemon/pull/277),
  [`63bf576`](https://github.com/worgarside/home-assistant-appdaemon/commit/63bf5766e6a0ca78d482ba1267263f97dc0e8c9d))


## v0.27.0 (2026-07-30)

### Features

- Add habit type count sensors
  ([#272](https://github.com/worgarside/home-assistant-appdaemon/pull/272),
  [`40b354f`](https://github.com/worgarside/home-assistant-appdaemon/commit/40b354f70d700ecd216d9f6a638916dcc35ed9ce))

- **truelayer**: Introduce support for balance retrieval with variants
  ([#273](https://github.com/worgarside/home-assistant-appdaemon/pull/273),
  [`9f2ac24`](https://github.com/worgarside/home-assistant-appdaemon/commit/9f2ac24715dcfed87f5ddeab4d0cb9217d82d79b))


## v0.26.0 (2026-07-28)

### Refactoring

- Update job scheduling trigger to 'immediate' for all apps
  ([#271](https://github.com/worgarside/home-assistant-appdaemon/pull/271),
  [`d05f18c`](https://github.com/worgarside/home-assistant-appdaemon/commit/d05f18ce022958da85504843a924f2b75c8803b5))


## v0.25.0 (2026-07-28)

### Bug Fixes

- Correct "as of" date parsing to address inaccurate data display
  ([#270](https://github.com/worgarside/home-assistant-appdaemon/pull/270),
  [`8dfaaed`](https://github.com/worgarside/home-assistant-appdaemon/commit/8dfaaed31f5c30a0abe68b8ee39b50bf9bc1bee1))

### Features

- Add reauthorization handling for Monzo
  ([#269](https://github.com/worgarside/home-assistant-appdaemon/pull/269),
  [`4ea1e03`](https://github.com/worgarside/home-assistant-appdaemon/commit/4ea1e03a7eec156f008096fdc1583fe9d4ca3fa1))

- Add SLC timestamp sensors
  ([#268](https://github.com/worgarside/home-assistant-appdaemon/pull/268),
  [`2095c91`](https://github.com/worgarside/home-assistant-appdaemon/commit/2095c916d180e003a45640dd7e358e39acb5ffd1))

- **cursor**: Add Cursor usage monitoring and MQTT integration
  ([#266](https://github.com/worgarside/home-assistant-appdaemon/pull/266),
  [`fc4b99e`](https://github.com/worgarside/home-assistant-appdaemon/commit/fc4b99e7fd8a5ac194326299700da31dd7d845b5))

- **habit**: Add habit and mood tracking to Home Assistant
  ([#267](https://github.com/worgarside/home-assistant-appdaemon/pull/267),
  [`f1ca3cc`](https://github.com/worgarside/home-assistant-appdaemon/commit/f1ca3ccc0b9bda87b2b1ea4718b837dfce4a64cc))


## v0.24.1 (2026-07-26)

### Bug Fixes

- Improve polling logic for AC app
  ([#265](https://github.com/worgarside/home-assistant-appdaemon/pull/265),
  [`5bdec67`](https://github.com/worgarside/home-assistant-appdaemon/commit/5bdec67d134a5cf11a1f2053b4431e03e4faf92b))


## v0.24.0 (2026-07-22)

### Features

- Add SLC MQTT sensors ([#264](https://github.com/worgarside/home-assistant-appdaemon/pull/264),
  [`9c2dffa`](https://github.com/worgarside/home-assistant-appdaemon/commit/9c2dffa17d4cf10a830645077c612e9221177740))


## v0.23.0 (2026-07-17)

### Features

- Support automatic reauth for TrueLayer
  ([#261](https://github.com/worgarside/home-assistant-appdaemon/pull/261),
  [`6ba6eb1`](https://github.com/worgarside/home-assistant-appdaemon/commit/6ba6eb1433302da93ea0097c16d133f8db995e9b))


## v0.22.1 (2026-06-28)

### Bug Fixes

- Improve availability management
  ([#258](https://github.com/worgarside/home-assistant-appdaemon/pull/258),
  [`1a7a8c5`](https://github.com/worgarside/home-assistant-appdaemon/commit/1a7a8c509c9e8b9ff7716c0d169cb2a58d1c90e5))


## v0.22.0 (2026-06-27)

### Features

- Add Pro Breeze AC support
  ([#257](https://github.com/worgarside/home-assistant-appdaemon/pull/257),
  [`c533d16`](https://github.com/worgarside/home-assistant-appdaemon/commit/c533d1612f7e48c78c884e99bdc3ab048b14e858))

### Refactoring

- Overhaul AppDaemon tooling and type checks
  ([#256](https://github.com/worgarside/home-assistant-appdaemon/pull/256),
  [`fafef57`](https://github.com/worgarside/home-assistant-appdaemon/commit/fafef57128df772f175a995fe5af8c5268c4b4a4))

- **ci**: Replace poetry with uv and update dependency management
  ([`bca41fd`](https://github.com/worgarside/home-assistant-appdaemon/commit/bca41fd1562f918e69881d70652bd7389241b7ae))


## v0.21.1 (2025-11-18)


## v0.21.0 (2025-10-20)


## v0.20.0 (2025-07-30)

### Features

- Disable Cosmo app ([#229](https://github.com/worgarside/home-assistant-appdaemon/pull/229),
  [`1f9c7fa`](https://github.com/worgarside/home-assistant-appdaemon/commit/1f9c7fa12c90d89e74d3dbc2014283823e04e591))


## v0.19.0 (2025-03-15)


## v0.18.0 (2024-10-03)


## v0.17.2 (2024-09-19)


## v0.17.1 (2024-08-22)


## v0.17.0 (2024-08-21)


## v0.16.2 (2024-06-27)


## v0.16.1 (2024-06-25)


## v0.16.0 (2024-06-24)


## v0.15.0 (2024-05-26)


## v0.14.0 (2024-05-25)


## v0.13.0 (2024-05-18)


## v0.12.0 (2024-05-17)


## v0.11.0 (2024-05-16)


## v0.10.2 (2024-05-11)


## v0.10.1 (2024-03-03)


## v0.10.0 (2024-01-22)


## v0.9.9 (2024-01-10)


## v0.9.8 (2024-01-07)


## v0.9.7 (2024-01-06)


## v0.9.6 (2024-01-05)


## v0.9.5 (2024-01-02)


## v0.9.4 (2024-01-01)


## v0.9.3 (2024-01-01)


## v0.9.2 (2023-12-31)


## v0.9.1 (2023-12-31)


## v0.9.0 (2023-12-31)


## v0.8.6 (2023-12-09)


## v0.8.5 (2023-12-09)


## v0.8.4 (2023-12-08)


## v0.8.3 (2023-12-03)


## v0.8.2 (2023-12-02)


## v0.8.1 (2023-12-02)


## v0.8.0 (2023-12-02)


## v0.7.5 (2023-12-02)


## v0.7.4 (2023-12-01)


## v0.7.3 (2023-12-01)


## v0.7.2 (2023-11-29)


## v0.7.1 (2023-11-22)


## v0.7.0 (2023-11-15)


## v0.6.0 (2023-11-15)


## v0.5.0 (2023-11-11)


## v0.4.4 (2023-11-10)


## v0.4.3 (2023-11-05)


## v0.4.2 (2023-11-05)


## v0.4.1 (2023-11-05)


## v0.4.0 (2023-11-05)


## v0.3.1 (2023-11-01)


## v0.3.0 (2023-11-01)


## v0.2.0 (2023-10-26)


## v0.1.0 (2023-10-26)


## v0.0.1 (2023-10-22)

- Initial Release
