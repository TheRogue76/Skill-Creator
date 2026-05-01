---
id: src-8
url: https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/migrationstrategy/
title: Migration Strategy
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "This document outlines a general strategy that could be a good starting point. There is no one single approach that will work for all projects."
> (SRC: src-8 §Strategy)

> "express what is true now"
> (SRC: src-8 §Address Warnings)

- The migration strategy has three key steps: select a module, enable stricter checking with Swift 5, and address warnings (SRC: src-8 §Strategy)
- The migration process is inherently iterative — even a single change in one module can have a large impact on the state of the project as a whole (SRC: src-8 §Strategy)

## Behaviors and patterns

- Enabling complete concurrency checking in a module can yield many data-race safety issues reported by the compiler — hundreds, possibly even thousands of warnings are not uncommon (SRC: src-8 §Migration Strategy)
- Frequently you will find yourself making substantial progress with just a few changes, and your mental model of how the Swift concurrency system works will develop just as rapidly (SRC: src-8 §Migration Strategy)
- It can be easier to start with the outer-most root module in a project, which by definition is not a dependency of any other module — changes there can only have local effects, keeping work contained (SRC: src-8 §Begin from the Outside)
- Changes do not need to be contained to the module — dependencies under your control that have unsafe global/static variables or implicitly Sendable types can be the root cause of many warnings across your project and are often the best things to focus on first (SRC: src-8 §Begin from the Outside)
- Moving a project from Swift 5 with no checking directly to the Swift 6 language mode can be challenging; instead, you can incrementally enable more of the Swift 6 checking mechanisms while remaining in Swift 5 mode, which surfaces issues only as warnings and keeps build and tests functional as you progress (SRC: src-8 §Use the Swift 5 Language Mode)
- Start by enabling a single upcoming concurrency feature so you can focus on one specific type of problem at a time (SRC: src-8 §Use the Swift 5 Language Mode)
- Upcoming concurrency feature flags can be enabled independently and in any order (SRC: src-8 §Use the Swift 5 Language Mode)
- After addressing issues uncovered by upcoming feature flags, the next step is to enable data race safety for the module, which turns on all of the compiler's remaining data isolation checks (SRC: src-8 §Use the Swift 5 Language Mode)
- The guiding principle when investigating warnings is to express what is true now — resist the urge to refactor your code to address issues (SRC: src-8 §Address Warnings)
- Minimize the amount of change necessary to get to a warning-free state with complete concurrency checking; afterward, treat any unsafe opt-outs you applied as indicators of follow-on refactoring opportunities to introduce a safer isolation mechanism (SRC: src-8 §Address Warnings)
- At first you will likely be employing techniques to disable or work around data isolation problems; once you reach a stopping point for a higher-level module, target one of its dependencies that required a workaround (SRC: src-8 §Iteration)
- You don't have to eliminate all warnings to move on — sometimes very minor changes can have a significant impact, and you can always return to a module once one of its dependencies has been updated (SRC: src-8 §Iteration)

## Caveats and pitfalls

- "Don't panic." (in the face of hundreds or thousands of warnings when first enabling complete concurrency checking) (SRC: src-8 §Migration Strategy)
- "This guidance should not be interpreted as a recommendation. You should feel confident about using other approaches." (SRC: src-8 §Migration Strategy)
- "Resist the urge to refactor your code to address issues." (SRC: src-8 §Address Warnings)

## Related claims worth verifying

- Source references "Unsafe Global and Static Variables" and "Implicitly Sendable Types" sections in the CommonProblems guide as common root causes of warnings but does not define them here (SRC: src-8 §Begin from the Outside). Likely needs another source.
- Source references an "EnableDataRaceSafety" guide for turning on all remaining data isolation checks but does not detail the mechanism here (SRC: src-8 §Use the Swift 5 Language Mode). Likely needs another source.
- Source mentions "upcoming concurrency feature" flags as enable-independently switches but does not enumerate the specific flags (SRC: src-8 §Use the Swift 5 Language Mode). Likely needs another source.
- Source defers to a CommonProblems guide for techniques to address common problems (SRC: src-8 §Address Warnings). Likely needs another source.
