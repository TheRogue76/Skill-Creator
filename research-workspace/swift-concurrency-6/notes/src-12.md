---
id: src-12
url: https://www.swift.org/blog/announcing-swift-6/
title: Announcing Swift 6
author: Holly Borla
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Swift 6 now includes a new, opt-in language mode that extends Swift's safety guarantees to prevent data races in concurrent code by diagnosing potential data races in your code as compiler errors."
> (SRC: src-12 §Concurrency)

- Swift 6 introduces an opt-in language mode that extends Swift's safety guarantees to prevent data races in concurrent code, diagnosing potential data races as compiler errors (SRC: src-12 §Concurrency)
- Swift 6 ships with a new Synchronization library for low-level concurrency APIs, including atomic operations and a new mutex API (SRC: src-12 §Concurrency)
- Typed throws lets functions specify the type of error they throw as part of the function signature (SRC: src-12 §Typed throws)

## Behaviors and patterns

- Data-race safety checks were previously available as warnings in Swift 5.10 through the `-strict-concurrency=complete` compiler flag (SRC: src-12 §Concurrency)
- Swift 6 has improved `Sendable` inference and new compiler analysis for transferring mutable state from one actor to another, which reduces false positives in data-race safety warnings compared to Swift 5.10 (SRC: src-12 §Concurrency)
- Migration guidance for the Swift 6 language mode is at Swift.org/migration (SRC: src-12 §Concurrency)
- Swift 6 marks the start of the journey to make data-race safety dramatically easier; usability of data-race safety remains an area of active development (SRC: src-12 §Concurrency)
- A function declared as `throws` (without a specific error type) is equivalent to `throws(any Error)`; a non-throwing function is equivalent to `throws(Never)` (SRC: src-12 §Typed throws)
- Calls to functions that are `throws(Never)` are non-throwing and don't require error handling at the call site (SRC: src-12 §Typed throws)
- Typed throws can be used in generic functions to propagate error types from parameters more precisely than `rethrows` (SRC: src-12 §Typed throws)
- The new `Atomic` type in the Synchronization library is based on `~Copyable` (SRC: src-12 §Ownership)

## Code examples

```swift
// From src-12 §Typed throws
func parseRecord(from string: String) throws(ParseError) -> Record {
// ...
}
```

```swift
// From src-12 §Typed throws
do {
let record = try parseRecord(from: myString)
} catch {
// 'error' has type 'ParseError'
}
```

```swift
// From src-12 §Typed throws
extension Sequence {
func map<T, E>(_ body: (Element) throws(E) -> T) throws(E) -> [T] {
// ...
}
}
```

## Related claims worth verifying

- The Synchronization library's mutex API is mentioned but not detailed (SRC: src-12 §Concurrency). Likely needs another source.
- Improved `Sendable` inference details and the "transferring mutable state" compiler analysis (sending/region-based isolation) are mentioned without specifics (SRC: src-12 §Concurrency). Likely needs another source.
- Migration steps to the Swift 6 language mode are referenced via Swift.org/migration but not described here (SRC: src-12 §Concurrency). Likely needs another source.
