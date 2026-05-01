---
id: src-49
url: https://www.massicotte.org/concurrency-6_1/
title: New Concurrency Stuff with 6.1
author: Matt Massicotte
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

- Swift 6.1 has a beta release that includes several concurrency-related items (SRC: src-49 §New Concurrency Stuff with 6.1).
- "Isolated synchronous deinit" is the name of a proposal that allows `deinit` to be isolated to an actor (SRC: src-49 §Isolated synchronous deinit).
- "Allow nonisolated to prevent global actor inference" expands the use of `nonisolated` to better control global isolation inference (SRC: src-49 §Allow nonisolated to prevent global actor inference).
- "Allow TaskGroup's ChildTaskResult Type To Be Inferred" is a quality-of-life improvement for the `with*TaskGroup` family of APIs (SRC: src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred).

## Behaviors and patterns

- The isolated synchronous deinit proposal went through eight steps in its review process, indicating the complexity of the problem (SRC: src-49 §Isolated synchronous deinit).
- Many people have been surprised that `deinit` wasn't isolated; it doesn't always cause issues but it does come up (SRC: src-49 §Isolated synchronous deinit).
- The concurrency migration guide suggests workarounds for non-isolated `deinit`, but it can occasionally be a real problem (SRC: src-49 §Isolated synchronous deinit).
- Isolated `deinit` requires explicit opt-in via the `isolated` keyword because applying it automatically would be source-breaking (SRC: src-49 §Isolated synchronous deinit).
- Isolated `deinit` has a performance cost that developers should be aware of, though the author does not think you have to be afraid of it (SRC: src-49 §Isolated synchronous deinit).
- Update note: while trying to test isolated synchronous deinit, the author was unable to get it to work; it has been pulled from 6.1 and delayed to a future release (SRC: src-49 §Isolated synchronous deinit).
- Before 6.1, applying a non-isolated protocol to a `MainActor` type required marking each conforming method `nonisolated` individually in an extension (SRC: src-49 §Allow nonisolated to prevent global actor inference).
- With 6.1, you can shift `nonisolated` onto the extension declaration itself (e.g., `nonisolated extension MainActorType: NotIsolated`) (SRC: src-49 §Allow nonisolated to prevent global actor inference).
- `nonisolated` can now be used in inheritance clauses and other spots beyond individual members (SRC: src-49 §Allow nonisolated to prevent global actor inference).
- When working with `TaskGroup`, you previously always had to provide some clue about the types involved, e.g., `withTaskGroup(of: Message.self)` (SRC: src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred).
- With Swift 6.1, the `(of: Message.self)` argument is no longer necessary; the result type can be inferred (SRC: src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred).
- The type inference for `TaskGroup`'s child result type is not magic, and there are some patterns that will defeat it, but they are rare (SRC: src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred).
- Swift 6.1 contains a bunch of diagnostic improvements; nothing life-changing, but welcome (SRC: src-49 §Other improvements).
- Swift 6.1 improves situations where the compiler was too conservative with the `sending` keyword; many previously-encountered issues have been addressed (SRC: src-49 §Other improvements).
- The author reflects that these `sending`-related fixes are probably technically improvements to the region-based isolation system rather than `sending` specifically (SRC: src-49 §Other improvements).

## Code examples

```swift
// From src-49 §Isolated synchronous deinit
@MainActor
class SomeMainClass {
    isolated deinit() {
        // this is now MainActor!
    }
}
```

```swift
// From src-49 §Allow nonisolated to prevent global actor inference
protocol NotIsolated {
    func doStuff()
    func doThings()
}

@MainActor
class MainActorType {
}
```

```swift
// From src-49 §Allow nonisolated to prevent global actor inference
// Pre-6.1 approach
extension MainActorType : NotIsolated {
    nonisolated func doStuff() {
    }

    nonisolated func doThings() {
    }
}
```

```swift
// From src-49 §Allow nonisolated to prevent global actor inference
// 6.1 approach
nonisolated extension MainActorType : NotIsolated {
    func doStuff() {
    }

    func doThings() {
    }
}
```

```swift
// From src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred
// Pre-6.1: explicit child result type required
let messages = await withTaskGroup(of: Message.self) { group in
    // ...
}
```

```swift
// From src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred
// 6.1: result type can be inferred
let messages = await withTaskGroup { group in
    // the result type can now be inferred!
}
```

## Caveats and pitfalls

- "While trying to test this feature, I was unable to get it to work. I, incorrectly, assumed that was just a beta thing. Turns out this has been pulled from 6.1 and will be delayed to a future release." (SRC: src-49 §Isolated synchronous deinit)
- "You do have to explicitly opt into this functionality with that `isolated` keyword. First, because applying it automatically would be source-breaking. But second, this behavior has a performance cost." (SRC: src-49 §Isolated synchronous deinit)
- "The type inference happening here is not magic, and there are some patterns that will defeat it." (SRC: src-49 §Allow TaskGroup's ChildTaskResult Type To Be Inferred)

## Related claims worth verifying

- The author references a now-approved vision document to improve the approachability of data-race safety, mentioned only in passing (SRC: src-49 §What's Next?). Likely needs another source.
- The article alludes to "other changes that may be coming" related to expanded `nonisolated` use but does not specify them (SRC: src-49 §Allow nonisolated to prevent global actor inference). Likely needs another source.
- The article mentions region-based isolation as the underlying system being improved, but does not define or detail it (SRC: src-49 §Other improvements). Likely needs another source.
