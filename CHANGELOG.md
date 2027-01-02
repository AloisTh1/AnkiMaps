# CHANGELOG

<!-- version list -->

## v2.9.0 (2027-01-02)

### Features

- Offer new versions from GitHub when Anki starts
  ([#14](https://github.com/AloisTh1/AnkiMaps/pull/14),
  [`6ded41c`](https://github.com/AloisTh1/AnkiMaps/commit/6ded41cee5544f6aeb9fe320718cadbb906bffe5))


## v2.8.4 (2027-01-02)

### Bug Fixes

- Remove leftover links from the release notes, now called What's New
  ([#12](https://github.com/AloisTh1/AnkiMaps/pull/12),
  [`e31df12`](https://github.com/AloisTh1/AnkiMaps/commit/e31df12bb13a9f1d6b734b1a6ae23b5f0484ea0f))

### Documentation

- Center the logo in the README ([#13](https://github.com/AloisTh1/AnkiMaps/pull/13),
  [`3a4568a`](https://github.com/AloisTh1/AnkiMaps/commit/3a4568abff9ac212e692346d7f9208cfa676287c))


## v2.8.3 (2026-12-30)

### Bug Fixes

- Outline the logo's letters in white so they stand out on dark backgrounds
  ([#11](https://github.com/AloisTh1/AnkiMaps/pull/11),
  [`0c16014`](https://github.com/AloisTh1/AnkiMaps/commit/0c16014ba868227b396523d68c82b34825187ab6))


## v2.8.2 (2026-12-30)

### Bug Fixes

- Share suspended notes, and repair the S and Ctrl+M shortcuts
  ([#10](https://github.com/AloisTh1/AnkiMaps/pull/10),
  [`8241930`](https://github.com/AloisTh1/AnkiMaps/commit/8241930bf2095ba3c65df8179e63601191a31a5a))


## v2.8.1 (2026-12-30)

### Bug Fixes

- Redraw the logo with clean edges and no empty margins
  ([#9](https://github.com/AloisTh1/AnkiMaps/pull/9),
  [`17f54e9`](https://github.com/AloisTh1/AnkiMaps/commit/17f54e9d9350580c5df8ed7921549e9fdeb7a733))


## v2.8.0 (2026-10-12)

### Bug Fixes

- Fail releases on build errors and refresh uncached metadata
  ([`9146112`](https://github.com/AloisTh1/AnkiMaps/commit/9146112817d0810c3acf44c5695a6c53b1bca833))

- Keep lockfile version in sync during releases
  ([`14767a6`](https://github.com/AloisTh1/AnkiMaps/commit/14767a61156b73fa6ca6a3667dcad7da97c8fc89))

### Documentation

- Illustrate minimap navigation for the release
  ([`ef1235a`](https://github.com/AloisTh1/AnkiMaps/commit/ef1235a55b11c4f6e338fd46d426974b7e7a4c5f))

### Features

- Add minimap navigation for large maps
  ([`a8dfcb2`](https://github.com/AloisTh1/AnkiMaps/commit/a8dfcb2bb7110bc24bc7f8f3bbe30ccf6b315106))


## v2.7.0 (2026-07-13)

### Bug Fixes

- Handle filtered deck build errors
  ([`a700126`](https://github.com/AloisTh1/AnkiMaps/commit/a700126d7303df87a0cc4fcc36d59acc101ffb78))

### Documentation

- Add repository contributor guidelines
  ([`7f279fa`](https://github.com/AloisTh1/AnkiMaps/commit/7f279faacd683d5523dee41e64e92215944db995))

### Features

- Make map deletions undoable
  ([`a086a6f`](https://github.com/AloisTh1/AnkiMaps/commit/a086a6fd51231c6e118e1fda9514815097ab9fed))

- Render MathJax in mind map notes
  ([`edd596a`](https://github.com/AloisTh1/AnkiMaps/commit/edd596abc9dda0615db6ccacd1c93dfa68a7b26e))

- Show release notes after updates
  ([`4f27090`](https://github.com/AloisTh1/AnkiMaps/commit/4f270904d59d97b85fbd07e5075ea612c69f4303))


## v2.6.0 (2026-05-24)

### Features

- Add news box to landing page
  ([`b78132d`](https://github.com/AloisTh1/AnkiMaps/commit/b78132da18a761a73855e0ce2b653b9ebff0d488))


## v2.5.0 (2026-05-24)

### Features

- Add cloze blur toggle
  ([`0ac726b`](https://github.com/AloisTh1/AnkiMaps/commit/0ac726b31755b7c11daef4452e81255c11fe930c))


## v2.4.5 (2026-05-06)

### Bug Fixes

- Persist dark mode styling
  ([`5239d6c`](https://github.com/AloisTh1/AnkiMaps/commit/5239d6c4c74bd1aa83a83c95eb784ec24eb8edf7))


## v2.4.4 (2026-04-14)

### Bug Fixes

- Clarify mindmap recovery instructions
  ([`c858d35`](https://github.com/AloisTh1/AnkiMaps/commit/c858d35ef1e9b8191264aadae89a03937cb0865f))


## v2.4.3 (2026-04-14)

### Bug Fixes

- Add lost mindmaps recovery notice
  ([`eeb1cdf`](https://github.com/AloisTh1/AnkiMaps/commit/eeb1cdf0c820b4d72ee791fd9a093214bffc1e46))


## v2.4.2 (2026-04-14)

### Bug Fixes

- Store user files in loaded addon folder
  ([`e56ba7b`](https://github.com/AloisTh1/AnkiMaps/commit/e56ba7b147332ded3146262babaa53cf000c98f4))


## v2.4.1 (2026-04-14)

### Bug Fixes

- Read version from loaded addon manifest
  ([`ffc0d19`](https://github.com/AloisTh1/AnkiMaps/commit/ffc0d19961e8341cfb82745118c0d2eefd4956da))


## v2.4.0 (2026-04-14)

### Features

- Update landing page controls
  ([`18faf6d`](https://github.com/AloisTh1/AnkiMaps/commit/18faf6d12fe2c7f77cc8045fa4629b106ca0f831))


## v2.3.1 (2026-04-13)

### Bug Fixes

- Only run semantic-release publish when a new version is created
  ([`7b97b25`](https://github.com/AloisTh1/AnkiMaps/commit/7b97b25956e8df1b3a8eebb3b322a31e0f89e565))


## v1.0.0 (2026-04-13)

- Initial Release

## v1.0.0 (2026-02-28)

- Initial Release

## v1.0.0 (2026-02-28)

- Initial Release

## v2.1.0 (2026-02-28)

### Features

- Open source release
  ([`a6b119a`](https://github.com/AloisTh1/AnkiMaps/commit/a6b119a17872a7fb9b66cd0b758031ee4e8dbd85))


## v2.0.1 (2026-02-23)

### Bug Fixes

- **landing**: Update tutorial channel URL to @ankimaps
  ([`2ddeded`](https://github.com/AloisTh1/AnkiMaps/commit/2ddeded2300cfdad9de298f03b908ebc0c41155c))


## v2.0.0 (2026-02-23)

### Features

- **AnkiMaps**: Improved front-end, removed tutorial deck
  ([`a276948`](https://github.com/AloisTh1/AnkiMaps/commit/a276948f03940d8d98f72903f94df2cd968d7efb))

- **AnkiMaps**: Remove legacy runtime version plumbing and harden undo/redo shortcut routing
  ([`5fd310f`](https://github.com/AloisTh1/AnkiMaps/commit/5fd310fe68aeebd062a1158879715be4f72c96ea))

- **AnkiMaps**: Single map import/export
  ([`c17e096`](https://github.com/AloisTh1/AnkiMaps/commit/c17e096d9ea47382d9cbf0ae706c4aa544b27149))

### Breaking Changes

- **AnkiMaps**: Packaging no longer generates or relies on src/common/version.py;
  legacy runtime version constants were removed.


## v1.3.0 (2026-02-22)

### Documentation

- Split readme and architecture
  ([`b7464c9`](https://github.com/AloisTh1/AnkiMaps/commit/b7464c96799bc12c1678614e75cb6902146e830f))

### Features

- **AnkiMaps**: Add all dbs export
  ([`5216eea`](https://github.com/AloisTh1/AnkiMaps/commit/5216eeaf08b1a19d0e6ecc57b8b048dc17e9c46d))

- **AnkiMaps**: Add undo/redo logic
  ([`36f6805`](https://github.com/AloisTh1/AnkiMaps/commit/36f680586837a30624b925ad65470f37d34a8a01))

- **AnkiMaps**: Front end and pdf, jpeg export
  ([`ffa6042`](https://github.com/AloisTh1/AnkiMaps/commit/ffa6042ac18f00e9938ec49f7aa3a575f6971b87))

- **menus**: Add mindmaps filtering, and sort
  ([`d9053af`](https://github.com/AloisTh1/AnkiMaps/commit/d9053af1b4f505e4a8ecdba4916a412e94f618bf))

- **menus**: Add open mindmap button, style
  ([`4055d07`](https://github.com/AloisTh1/AnkiMaps/commit/4055d0783639072295215c2495ce5f7987f84268))


## v1.2.0 (2026-02-22)

### Features

- Ankimaps display mindmap statistics
  ([`f85320c`](https://github.com/AloisTh1/AnkiMaps/commit/f85320c654bcb45a6ba19f16888b7353a872abf2))

- **releases**: Automatic versionning
  ([`6074c48`](https://github.com/AloisTh1/AnkiMaps/commit/6074c48f1046241b3d8a593a9c9e03f7d560a1a8))


## v1.1.0 (2026-02-22)

### Features

- **releases**: Better releases
  ([`07cd7a1`](https://github.com/AloisTh1/AnkiMaps/commit/07cd7a1806e7fc1380df16c03db29a425f1599ab))


## v1.0.0 (2026-02-22)

- Initial Release
