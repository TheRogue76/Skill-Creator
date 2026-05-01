---
id: src-55
url: https://github.com/swiftlang/swift-migration-guide
title: swiftlang/swift-migration-guide README
author: null
accessed: 2026-05-01
type: repo
status: complete
transcript_url: null
---

## Key concepts

> "This repository contains the source for The Swift Concurrency Migration Guide, which is built using Swift-DocC."
> (SRC: src-55 §The Swift Concurrency Migration Guide)

- The repository is named `swiftlang/swift-migration-guide` and is hosted as a public repo under the `swiftlang` organization (SRC: src-55 §swiftlang/swift-migration-guide).

## Behaviors and patterns

- The guide's source content is built with Swift-DocC, the Swift documentation compiler (SRC: src-55 §The Swift Concurrency Migration Guide).
- Contribution instructions are provided via a separate `CONTRIBUTING.md` file referenced from the README under "See the contributing guide for instructions on contributing to the Swift Migration Guide" (SRC: src-55 §Contributing).
- To build the guide locally, run `docc preview Guide.docc` from the repository's root directory (SRC: src-55 §Building).
- After running DocC, opening the link that `docc` outputs displays a local preview of the guide in the browser (SRC: src-55 §Building).
- If DocC was installed via a Swift.org toolchain, the `docc` binary lives in `usr/bin/` relative to the toolchain's installation path, and the shell's `PATH` must include that directory (SRC: src-55 §Building).
- If DocC was installed via Xcode, the build command becomes `xcrun docc` instead of plain `docc` (SRC: src-55 §Building).
- The repository is licensed under Apache-2.0 (SRC: src-55 §License).
- The repository ships a Code of Conduct and a Security policy as listed in the Resources sidebar (SRC: src-55 §Resources).

## Code examples

```sh
# From src-55 §Building
docc preview Guide.docc
```

```sh
# From src-55 §Building
xcrun docc
```

## Repository structure

- Top-level folders include `.github`, `Guide.docc`, `Sources`, `Tests/Library`, and `bin` (SRC: src-55 §Folders and files).
- Top-level files include `.editorconfig`, `.gitattributes`, `.gitignore`, `CONTRIBUTING.md`, `LICENSE.txt`, `Package.swift`, and `README.md` (SRC: src-55 §Folders and files).
- Reported language composition: Markdown 82.9%, Swift 15.5%, Other 1.6% (SRC: src-55 §Languages).

## Related claims worth verifying

- The README states that the guide is built with Swift-DocC but does not enumerate the guide's actual chapter content; the substantive concurrency-migration material lives inside `Guide.docc` and is not visible in the README itself (SRC: src-55 §The Swift Concurrency Migration Guide). Likely needs another source (the rendered guide pages).
- The README references a `CONTRIBUTING.md` for the contribution model but does not inline its contents (SRC: src-55 §Contributing). Likely needs another source if the contribution workflow details are required.
