---
id: src-45
url: https://www.massicotte.org/mistakes-with-concurrency/
title: Making Mistakes with Swift Concurrency
author: Matt Massicotte
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Behaviors and patterns

- Disabling concurrency warnings in Swift 5 mode produces "an extremely unsafe dialect of the language" with basically no rules; the compiler-based concurrency system cannot work when checks are disabled (SRC: src-45 §I'm running into problems, but warnings are disabled).
- Writing code with warnings disabled can build an incorrect mental model of how the language works, which may move a project away from Swift 6 readiness rather than closer (SRC: src-45 §I'm running into problems, but warnings are disabled).
- The Swift 6 migration timeline is "going to be measured in years"; for larger teams or low-modularity projects, an immediate migration is hard to justify because language mode is per-module (SRC: src-45 §I have to migrate to Swift 6 mode now).
- Per-module language mode can be used as justification for modularization efforts (SRC: src-45 §I have to migrate to Swift 6 mode now).
- The Swift 6 compiler still supports the Swift 4 language mode (released 2017), so projects can stay on Swift 5 in the medium-term and bridge back to GCD where needed; libraries are an exception because the ecosystem will increasingly require updated APIs (SRC: src-45 §I want to ignore this stuff and I can't).
- "A great pattern for most projects is lots of `@MainActor` with some little bits of `nonisolated` here and there to get stuff off the main thread." (SRC: src-45 §Non-isolated is unsafe)

## Caveats and pitfalls

- "Needing lots of stuff to be `Sendable` is a usually sign you have too many isolation boundaries. A big cause of this is introducing too many actors into your code." (SRC: src-45 §Everything should be Sendable)
- Actors are an advanced tool; "you should be sticking to the binary main/not-main until you are very comfortable with isolation before trying them out." (SRC: src-45 §Actors are FIFO)
- "Actors are not queues" — material that presents `actor` as FIFO is misleading (SRC: src-45 §Actors are FIFO).
- `nonisolated` does not turn off compiler protection; the compiler still prevents mistakes. The dangerous opt-outs are `@unchecked` and `nonisolated(unsafe)` (SRC: src-45 §Non-isolated is unsafe).
- Reference types are usually not appropriate to mark `Sendable`; value types possibly or probably are (SRC: src-45 §Everything should be Sendable).
- Establishing an async context with `Task { ... }` is easy mechanically but ordering of work is tricky; the mental model is that any `Task` body could begin with `try await Task.sleep(for: .seconds(0...10))`, i.e., arbitrary delay (SRC: src-45 §Establishing an async context is easy).
- "If you just put `@unchecked Sendable` and `@preconcurrency` all over your code base, did you really achieve something useful? I think the answer is very clear: absolutely." — these opt-outs are a legitimate starting point that "really can help minimize disruption while also introducing some stronger safety guarantees" (SRC: src-45 §Unsafe opt-outs defeat the purpose).
- Many existing APIs remain incorrectly annotated for concurrency; this can range from annoying to catastrophic interoperability problems (SRC: src-45 §Legacy APIs are easy to use).
- Accidentally running work off the main thread is "the simplest and most straight-forward concurrency problem you could possibly have" and was historically pervasive in crash data — Swift 6 is solving a real problem (SRC: src-45 §Swift 6 is solving a problem that does not exist).

## Code examples

```swift
// From src-45 §Establishing an async context is easy
// Mental model: every Task could begin with random delay
Task {
    let delay: Int = (0...10).randomElement()!
    try await Task.sleep(for: .seconds(delay))
    // .. Your code
}
```
