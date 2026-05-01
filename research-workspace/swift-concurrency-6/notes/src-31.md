---
id: src-31
url: https://www.swift.org/blog/ready-for-swift-6/
title: Plotting a Path to a Package Ecosystem without Data Race Errors
author: null
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Data races can lead to crashes, inconsistent behaviour, and performance issues in apps"
> (SRC: src-31 §Overview)

- Swift 6 introduces compile-time data race safety checking for code that opts into the new language mode (SRC: src-31 §Overview).
- Modules can adopt Swift 6 language mode independently, but the ecosystem gains maximum protection only when all packages transition together (SRC: src-31 §Language Mode Adoption).

## Behaviors and patterns

- The Swift Package Index created a "Ready for Swift 6" monitoring dashboard that tracks ecosystem readiness for Swift 6 data race safety (SRC: src-31 §Tracking Progress).
- Checks have been run using Swift 6 nightly toolchains since early May (SRC: src-31 §Tracking Progress).
- Over 43% of packages now compile with zero data race errors (SRC: src-31 §Tracking Progress).
- Errors are reducing steadily week-to-week as platform SDKs gain `Sendable` conformance (SRC: src-31 §Tracking Progress).
- The Swift Package Index displays a "Safe from data races" badge for packages that compile with zero errors under complete strict concurrency checks (SRC: src-31 §Data Race Safety Indicators).
- Swift 6 compatibility and data race safety are distinct: a package can show Swift 6 compatibility while still containing data race safety errors (SRC: src-31 §Compatibility vs. Data Race Safety).
- The compatibility matrix reflects whether code compiles under the author's specified language mode, not whether strict concurrency checks pass (SRC: src-31 §Compatibility vs. Data Race Safety).
- Adoption decisions for Swift 6 language mode remain with individual package developers (SRC: src-31 §Compatibility vs. Data Race Safety).
- Package authors are encouraged to migrate to Swift 6 language mode to contribute to ecosystem-wide safety (SRC: src-31 §Call to Action).

## Related claims worth verifying

- Article references platform SDKs adding `Sendable` conformance over time but does not enumerate which SDKs or which types (SRC: src-31 §Tracking Progress). Likely needs another source.
- Article mentions "complete strict concurrency checks" as the bar for the safety badge but does not define the exact build setting (SRC: src-31 §Data Race Safety Indicators). Likely needs another source.
