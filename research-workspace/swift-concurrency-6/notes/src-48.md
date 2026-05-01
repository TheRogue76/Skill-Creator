---
id: src-48
url: https://www.massicotte.org/default-isolation-swift-6_2/
title: Default isolation with Swift 6.2
author: Matt Massicotte
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "Without annotations or anything else involved, the default static isolation is `nonisolated`."
> (SRC: src-48 §Static Isolation)

> "Actors, types that conform to the `Actor` protocol, are what implement the isolation mechanism at runtime. But, note that this type is optional. There could be no actor at all. A `nil` here corresponds to `nonisolated`."
> (SRC: src-48 §What does `nonisolated` mean?)

- Isolation can be modeled entirely as a type: `typealias Isolation = (any Actor)?` — `nil` corresponds to `nonisolated` (SRC: src-48 §What does `nonisolated` mean?)
- Visibility is used as an analogy for isolation: both are statically defined by the source, both have a default, and both have no dynamic component (SRC: src-48 §Visibility)
- "Language dialect" is defined as: "The meaning of the code depends on an external setting not present in the source." (SRC: src-48 §A new dialect)

## Behaviors and patterns

- Swift 6.2 brings 11 concurrency-related proposals; control over default isolation is one of the most interesting (SRC: src-48 §intro)
- Every declaration has a well-defined static isolation; the default (when nothing is specified) is `nonisolated` (SRC: src-48 §Static Isolation)
- `nonisolated` does not mean unsafe — many things are inherently thread-safe (e.g. immutable globals like `let global = 42`) (SRC: src-48 §What does `nonisolated` mean?)
- A mutable global (`var global = 42`) is unsafe under a `nonisolated` default and the compiler will reject it (SRC: src-48 §What does `nonisolated` mean?)
- A `nonisolated` default acts as a "presumption of concurrency": the compiler assumes all code has no isolation, and because Swift 6 forbids data races, all non-isolated code must be thread-safe by other means (SRC: src-48 §The Problem)
- The `nonisolated` default forces the developer to think about concurrency even for toy programs that have no concurrency, undermining progressive disclosure (SRC: src-48 §The Problem)
- Many Swift projects are primarily, sometimes exclusively, composed of main-thread state; for those, `nonisolated` is not a great default (SRC: src-48 §The Problem)
- SE-0466 introduces a way to control the default isolation for a module (SRC: src-48 §Controlling the default)
- For SwiftPM packages, the mechanism uses a new `SwiftSetting` called `defaultIsolation`; passing `MainActor.self` makes the compiler assume a `@MainActor` default (SRC: src-48 §Controlling the default)
- Passing `nil` to `defaultIsolation`, or omitting the setting, preserves the current `nonisolated` default — the new behavior is opt-in (SRC: src-48 §Controlling the default)
- With a `@MainActor` default, `var global = 42` compiles; with a `nonisolated` default it does not — so the same source has different meaning depending on the setting (SRC: src-48 §A new dialect)
- SE-0478 (not yet accepted at time of writing) introduces an in-source way to control default isolation via a top-level `typealias DefaultIsolation = MainActor` (or `= nonisolated`), applying only to the current file and overriding module-level settings (SRC: src-48 §Another option)
- SE-0449 (shipped in Swift 6.1) makes `nonisolated` usable in many more contexts, which matters more once the default is no longer guaranteed (SRC: src-48 §Another option)
- Choosing a universal default isn't obvious: `@MainActor` may suit UI-heavy apps but becomes less clear below the UI, and is questionable for server-side or embedded projects — hence per-module control (SRC: src-48 §A new dialect)
- Setting the default to `@MainActor` can remove the need to think about concurrency entirely, making Swift 6 more friendly for true beginner programmers (SRC: src-48 §Choosing a default)

## Code examples

```swift
// From src-48 §Static Isolation
func howIsThisIsolated() {
}
```

```swift
// From src-48 §What does `nonisolated` mean?
typealias Isolation = (any Actor)?
```

```swift
// From src-48 §What does `nonisolated` mean?
let global = 42
```

```swift
// From src-48 §What does `nonisolated` mean?
var global = 42
```

```swift
// From src-48 §Controlling the default
let package = Package(
    name: "Test",
    products: [
        .library(name: "Test", targets: ["Test"]),
    ],
    targets: [
        .target(
            name: "Test",
            swiftSettings: [
                .defaultIsolation(MainActor.self) // <- !!
            ]
        ),
    ]
)
```

```swift
// From src-48 §Another option
private typealias DefaultIsolation = MainActor

// or

private typealias DefaultIsolation = nonisolated
```

## Caveats and pitfalls

- "Many people have been worried about this. 'Everything on the main thread? Performance is going to be terrible!' The concern makes sense. This has the potential to shift a lot of work onto the main thread." (SRC: src-48 §Whoa whoa whoa)
- The author's recommendation: "moving work off the main thread should be done with both care and intention. It is far easier to introduce some targeted concurrency into a `MainActor` type than it is to work with a non-isolated type." (SRC: src-48 §Whoa whoa whoa)
- "There's a tremendous amount of code out there that should be marked `@MainActor` but isn't." (SRC: src-48 §Whoa whoa whoa)
- The author prefers UI hangs over fundamentally-problematic concurrency design: "Give me UI hangs over that any day." (SRC: src-48 §Whoa whoa whoa)
- A `@MainActor` default creates a language dialect: "It is not possible to fully understand how or even if Swift code works without knowing this setting." (SRC: src-48 §A new dialect)
- The same code (e.g. `var global = 42`) compiles or fails depending on whether the module opts into a `@MainActor` default vs. `nonisolated` default — a Swift 6.2 / Swift 6 mode "Pop quiz" the author calls "unanswerable" without knowing the setting (SRC: src-48 §A new dialect)
- Author warns developers may "preemptively mark things as explicitly `nonisolated`, in case you want to experiment" — implying churn risk when toggling defaults (SRC: src-48 §Choosing a default)
- Author's current personal stance: "Right now, though, I see myself sticking with a `nonisolated` default. I need more experience trying this out with real systems before I make up my mind." (SRC: src-48 §Choosing a default)
- Author dislikes the language-dialect aspect: "I don't love the idea of a language dialect. But just because that could be a problem doesn't mean it actually will." (SRC: src-48 §Choosing a default)

## Related claims worth verifying

- SE-0466 — full text and acceptance status of the proposal that introduces `defaultIsolation` SwiftSetting (SRC: src-48 §Controlling the default). Likely needs another source.
- SE-0478 — proposal for in-source `DefaultIsolation` typealias; described as "not yet actually accepted" at time of writing (SRC: src-48 §Another option). Likely needs another source.
- SE-0449 — proposal allowing `nonisolated` in more contexts, shipped in Swift 6.1 (SRC: src-48 §Another option). Likely needs another source.
- "another significant change coming in 6.2 that I think complicates this even further" — referenced but not named in this article (SRC: src-48 §Choosing a default). Likely needs another source.
- Mention that Swift 6.1 had "three two changes" related to concurrency (SRC: src-48 §intro). Likely needs another source.
- How the `defaultIsolation` setting will be surfaced in Xcode is not yet known to the author (SRC: src-48 §Controlling the default). Likely needs another source.
