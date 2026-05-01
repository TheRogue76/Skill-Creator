---
id: src-4
url: https://developer.apple.com/documentation/swift/sendable
title: Sendable | Apple Developer Documentation
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "A thread-safe type whose values can be shared across arbitrary concurrent contexts without introducing a risk of data races."
> (SRC: src-4 §Sendable)

- `Sendable` values may have no shared mutable state, or may protect that state with a lock or by forcing access to a specific actor (SRC: src-4 §Overview).
- Sendable values can be safely passed from one concurrency domain to another, e.g. as arguments to an actor's methods (SRC: src-4 §Overview).
- The following can be marked sendable: value types; reference types with no mutable storage; reference types that internally manage access to their state; functions and closures (via `@Sendable`) (SRC: src-4 §Overview).
- The `Sendable` protocol has no required methods or properties, but has semantic requirements enforced at compile time (SRC: src-4 §Overview).
- Conformance to `Sendable` must be declared in the same file as the type's declaration (SRC: src-4 §Overview).
- `@unchecked Sendable` declares conformance without compiler enforcement; the programmer is responsible for correctness (e.g., guarding state with a lock or queue) (SRC: src-4 §Overview).
- `@unchecked Sendable` also disables the rule that conformance must be in the same file as the type's declaration (SRC: src-4 §Overview).

## Behaviors and patterns

- For an enumeration or structure to satisfy `Sendable`, it must have only sendable members and associated values (SRC: src-4 §Sendable Structures and Enumerations).
- Frozen structures and enumerations that meet the requirements implicitly conform to `Sendable` (SRC: src-4 §Sendable Structures and Enumerations).
- Structures and enumerations that aren't public and aren't marked `@usableFromInline` implicitly conform to `Sendable` when they meet the requirements (SRC: src-4 §Sendable Structures and Enumerations).
- Otherwise, conformance to `Sendable` must be declared explicitly (SRC: src-4 §Sendable Structures and Enumerations).
- Structures with nonsendable stored properties and enumerations with nonsendable associated values can be marked `@unchecked Sendable` after manual verification of the semantic requirements (SRC: src-4 §Sendable Structures and Enumerations).
- All actor types implicitly conform to `Sendable` because actors ensure all access to their mutable state is performed sequentially (SRC: src-4 §Sendable Actors).
- For a class to satisfy `Sendable` it must: be marked `final`; contain only stored properties that are immutable and sendable; have no superclass or have `NSObject` as the superclass (SRC: src-4 §Sendable Classes).
- Classes marked `@MainActor` are implicitly sendable because the main actor coordinates all access to its state; such classes can have stored properties that are mutable and nonsendable (SRC: src-4 §Sendable Classes).
- Classes that don't meet the requirements can be marked `@unchecked Sendable` after manual verification (SRC: src-4 §Sendable Classes).
- Sendable functions and closures are marked with the `@Sendable` attribute rather than conforming to the protocol (SRC: src-4 §Sendable Functions and Closures).
- Any values captured by a sendable function or closure must be sendable (SRC: src-4 §Sendable Functions and Closures).
- Sendable closures must use only by-value captures, and the captured values must be of a sendable type (SRC: src-4 §Sendable Functions and Closures).
- In a context that expects a sendable closure, a closure that meets the requirements implicitly conforms to `Sendable` — for example, in a call to `Task.detached(priority:operation:)` (SRC: src-4 §Sendable Functions and Closures).
- A closure can be explicitly marked sendable via `@Sendable` in a type annotation or before the closure's parameters (SRC: src-4 §Sendable Functions and Closures).
- For a tuple to satisfy `Sendable`, all its elements must be sendable; qualifying tuples implicitly conform to `Sendable` (SRC: src-4 §Sendable Tuples).
- Metatypes such as `Int.Type` implicitly conform to `Sendable` (SRC: src-4 §Sendable Metatypes).

## Code examples

```swift
// From src-4 §Sendable Functions and Closures
let sendableClosure = { @Sendable (number: Int) -> String in
    if number > 12 {
        return "More than a dozen."
    } else {
        return "Less than a dozen"
    }
}
```

## Caveats and pitfalls

- "You are responsible for the correctness of unchecked sendable types, for example, by protecting all access to its state with a lock or a queue."
  (SRC: src-4 §Overview)
- Marking a type `@unchecked Sendable` disables compile-time correctness checks (SRC: src-4 §Sendable Structures and Enumerations).
- `@unchecked Sendable` disables enforcement of the rule that conformance must be in the same file as the type's declaration (SRC: src-4 §Overview).

## Related claims worth verifying

- Page references the language-level concurrency model that `Task` is part of, pointing to https://docs.swift.org/swift-book/LanguageGuide/Concurrency.html (SRC: src-4 §Overview). Likely needs another source for full context.
