---
id: src-46
url: https://www.massicotte.org/problematic-patterns/
title: Problematic Swift Concurrency Patterns
author: Matt Massicotte
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "This is a term I've come up with for a type that uses more than one isolation domain internally."
> (SRC: src-46 §"Split Isolation")

- "Split Isolation" — a single type with multiple internal isolation domains (e.g. one non-isolated property and one `@MainActor` property on the same class) (SRC: src-46 §"Split Isolation").
- The purpose of an actor is to protect mutable state — actors without instance properties have no state to protect ("Stateless Actors") (SRC: src-46 §Stateless Actors).
- Actors are inherently asynchronous: synchronous methods cannot run on an actor from outside the actor itself (SRC: src-46 §Actors + Protocol With Synchronous Methods).

## Behaviors and patterns

- A split-isolation type is not `Sendable`; if created off the `MainActor` it can never be moved back to the `MainActor`, leaving the `MainActor` property inaccessible (SRC: src-46 §"Split Isolation").
- Recommended alternative to split isolation: apply a global actor to the type as a whole rather than to individual properties (SRC: src-46 §"Split Isolation").
- `Task.detached` is commonly (mis)used to get work off the `MainActor` because it resembles `DispatchQueue.global().async`; besides preventing isolation inheritance, it also drops priority and task-local values (SRC: src-46 §`Task.detached`).
- Recommended alternative to `Task.detached`: define the work as a `@concurrent` async function and call it with a plain `Task { await ... }` from the isolated context — explicit, free of side-effects, and forces removal of actor isolation at all call sites (SRC: src-46 §`Task.detached`).
- Explicit `Task` priorities can affect timing/performance and make priority inversions easy to introduce; the system mitigates this but the author recommends always commenting why the default is insufficient (SRC: src-46 §Explicit Priorities).
- `MainActor.run` is rarely the right solution; prefer letting Swift concurrency's static tools (e.g. `await doMainActorStuff()` directly) prevent misuse and keep code simpler (SRC: src-46 §`MainActor.run`).
- For "stateless actors" whose only purpose is to push work off the main thread, prefer a non-isolated `async` function instead of an actor (SRC: src-46 §Stateless Actors).
- Using `@preconcurrency import` to silence warnings when wrapping completion-handler APIs as async can change semantics — code may end up running on background threads — so the substitution must be reviewed carefully (SRC: src-46 §`@preconcurrency import` with Async Extensions).
- Global-actor-isolated types are already `Sendable`, so writing `@MainActor class SomeClass: Sendable {}` is redundant; not wrong, but a sign of confusion (SRC: src-46 §Redundant `Sendable` Conformances).
- In Swift 6, `@MainActor` closures are `Sendable` automatically (like other global-actor-isolated types), so a plain `@MainActor () -> Void` is often sufficient and less restrictive than `@MainActor @Sendable () -> Void`; the combined form is still required only for Swift 5 / Xcode 15 compatibility (SRC: src-46 §`@MainActor @Sendable` closures).
- `NS/CFRunLoop`-based APIs (e.g. `NSTimer`, JavaScriptCore) do not work correctly outside `MainActor` concurrency contexts; the typical fix is to drive them on the main thread (SRC: src-46 §RunLoop APIs).
- Conforming an actor to a protocol that has synchronous methods is usually problematic because actor methods are async from outside; in many such scenarios an actor is the wrong choice (SRC: src-46 §Actors + Protocol With Synchronous Methods).
- Compiler-generated async translations of Objective-C completion-handler methods are problematic unless the originating type is `MainActor`-isolated or `Sendable`; they typically cannot be used diagnostic-free without `@preconcurrency import` and may have different, unsafe semantics (SRC: src-46 §Using Obj-C->Async Translations).
- Avoid `DispatchSemaphore` / `DispatchGroup` to block on async work — eventual deadlock is the expected outcome (SRC: src-46 §Blocking for Async Work).
- Keep the amount of code inside concurrency-related closures small; compiler concurrency diagnostics involve code-flow analysis and become harder to interpret with large closure bodies (SRC: src-46 §Too Much Code in Closures).
- Prefer structured concurrency over unstructured `Task` creation when feasible: structured concurrency is simpler, supports automatic cancellation, and encourages static isolation requirements (SRC: src-46 §Unstructured When Structured Would Work).
- Non-`Sendable` types can still participate in concurrency via isolated parameters; adding async methods to non-`Sendable` types without isolated parameters almost never works correctly and indicates warnings have likely been suppressed (SRC: src-46 §Avoiding non-`Sendable` Types).
- Code that fires async side effects from `Task { ... }` inside a synchronous function is hard to test because there is nothing to directly await (SRC: src-46 §Testing).
- Adopting `AsyncSequence` is the most common pain point reported to the author; it is not inherently problematic but trouble is widespread (SRC: src-46 §Adopting AsyncSequence).
- The author cautions against blindly following "best practices"; the listed patterns "often don't work out" but judgement and experimentation are still encouraged (SRC: src-46 §"Best" practice).

## Code examples

```swift
// From src-46 §"Split Isolation"
class SomeClass {
    // non-isolated
    var name: String

    @MainActor
    var value: Int
}
```

```swift
// From src-46 §`Task.detached` — anti-pattern
@MainActor
doSomeStuff() {
    Task.detached {
        expensiveWork()
    }
}
```

```swift
// From src-46 §`Task.detached` — recommended alternative
@MainActor
doSomeStuff() {
    Task {
        await expensiveWork()
    }
}

@concurrent
func expensiveWork() async {
}
```

```swift
// From src-46 §Explicit Priorities
// Explain yourself here clearly! Are you sure?
Task(priority: .background) {
    await someNonCriticalWork()
}
```

```swift
// From src-46 §`MainActor.run`
// why do this...
await MainActor.run {
    doMainActorStuff()
}

// ... when this will usually work?
await doMainActorStuff()
```

```swift
// From src-46 §Redundant `Sendable` Conformances
@MainActor
class SomeClass: Sendable {
}
```

```swift
// From src-46 §`@MainActor @Sendable` closures
@MainActor @Sendable () -> Void
```

```swift
// From src-46 §Testing
func hasAsyncSideEffects() {
    Task {
        // these effects are hard to test
    }
}
```

## Caveats and pitfalls

- "Moving from completion handlers to async methods can change semantics and cause code to run on background threads. Be really careful here!" (SRC: src-46 §`@preconcurrency import` with Async Extensions).
- "Don't use `DispatchSemaphore` or `DispatchGroup` to wait on async work. It could be very rare, but you are eventually going to deadlock." (SRC: src-46 §Blocking for Async Work).
- "I would stay away unless you are 100% sure the translation makes sense. And if you cannot see the implementation, that could be impossible to determine." — on Obj-C → async translations (SRC: src-46 §Using Obj-C->Async Translations).
- On split isolation: "if you were to ever create one off of the `MainActor`, it could never be later moved back to the `MainActor`, making `value` inaccessible." (SRC: src-46 §"Split Isolation").
- On explicit priorities: "Priorities can have effects on timing and performance. The system is quite good about preventing it, but it's also easy to accidentally introduce priority inversions." (SRC: src-46 §Explicit Priorities).

## Related claims worth verifying

- Definition and exact semantics of `@concurrent` functions (SRC: src-46 §`Task.detached`). Likely needs another source.
- Swift 6 change that makes `@MainActor` closures implicitly `Sendable` — needs confirmation from Swift evolution / release notes (SRC: src-46 §`@MainActor @Sendable` closures). Likely needs another source.
- Use of "isolated parameters" to let non-`Sendable` types participate in concurrency (SRC: src-46 §Avoiding non-`Sendable` Types). Likely needs another source.
- Testing strategies for async side effects (Point-Free post referenced but not detailed) (SRC: src-46 §Testing). Likely needs another source.
- `AsyncSequence` adoption guidance — explicitly out of scope here (SRC: src-46 §Adopting AsyncSequence). Likely needs another source.
