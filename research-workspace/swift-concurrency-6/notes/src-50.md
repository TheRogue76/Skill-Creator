---
id: src-50
url: https://www.massicotte.org/step-by-step-conforming-to-protocols/
title: "Concurrency Step-by-Step: Conforming to Protocols"
author: Matt Massicotte
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "In the Swift 6 language mode, there are only two flags 'Approachable Concurrency' changes: `InferIsolatedConformances` and `NonisolatedNonsendingByDefault`."
> (SRC: src-50 §"Approachable Concurrency")

> "Something that does not require the protection of an actor is `nonisolated`."
> (SRC: src-50 §Nonisolated protocols)

> "This is known as a 'protocol conformance isolation mismatch'."
> (SRC: src-50 §Conformance Mismatch)

> "Static isolation is all about the stuff outside of function bodies. We are using a tool here called dynamic isolation. It's more about what's happening inside them."
> (SRC: src-50 §Dynamic isolation)

- "Approachable Concurrency" is an Xcode-specific build setting that controls a group of compiler flags; from the Swift compiler's perspective there is no such thing as "Approachable Concurrency" (SRC: src-50 §"Approachable Concurrency")
- A default isolation of `MainActor` and the settings in "Approachable Concurrency" are completely independent — neither the same nor interchangeable (SRC: src-50 §"Approachable Concurrency")
- Isolated conformances are a Swift 6.2 feature that allows expressing a conformance valid only for a particular global actor (SRC: src-50 §Isolated Conformances)
- `nonisolated` means a declaration does not require the protection of an actor; prior to Swift 5.5 the language had no way to express thread-safety, and `nonisolated` corresponds to that pre-actor world (SRC: src-50 §Nonisolated protocols)

## Behaviors and patterns

- With Xcode 26 defaults (`default-isolation: MainActor`, `InferIsolatedConformances: enabled`), adding `Equatable` to a `MainActor` `@Observable` class via a plain extension just works — because of implicit isolated conformances (SRC: src-50 §Is all well?)
- If you switch the default isolation to `MainActor`, the compiler will unconditionally enable `InferIsolatedConformances` implicitly (SRC: src-50 §Equality)
- With Swift 6.1-and-earlier semantics (`default-isolation: nonisolated`, `InferIsolatedConformances: disabled`), a `@MainActor` `Observable` class adding `Equatable` via extension fails with: "Conformance of 'ImageModel' to protocol 'Equatable' crosses into main actor-isolated code and can cause data races" (SRC: src-50 §Is all well?)
- The protocol conformance isolation mismatch problem is common enough to have its own section in the "Common Compiler Errors" page of the Swift 6 migration guide and is the target of two evolution proposals, SE-0423 and SE-0470 (SRC: src-50 §Nonisolated protocols)
- `Equatable` conceptually wants `nonisolated static func ==`; it is about checking equality and has no notion of thread-safety (SRC: src-50 §Nonisolated protocols)
- When a `@MainActor` type tries to conform to `Equatable`, the compiler infers `==` as `MainActor`-isolated by default, but `Equatable` requires it nonisolated — a method cannot be both usable from anywhere and only usable from the `MainActor` (SRC: src-50 §Conformance Mismatch)
- Solution 1 (dynamic isolation): mark `==` as `nonisolated` to match the protocol, then wrap the body in `MainActor.assumeIsolated { ... }` to access main-actor-isolated state; the compiler trusts but `assumeIsolated` will check at runtime and crash if not on the main thread (SRC: src-50 §Dynamic isolation)
- Dynamic isolation is necessary when the programmer knows something the compiler cannot determine from the type system alone — common with APIs not (or never) annotated for concurrency (SRC: src-50 §Dynamic isolation)
- Solution 2 (preconcurrency conformance, Swift 6.0+): write `extension ImageModel: @preconcurrency Equatable { ... }`; the compiler will no longer allow calling `==` off the `MainActor`, removes `Sendable` checks, and removes boilerplate (SRC: src-50 §Preconcurrency conformance)
- Semantically, `@preconcurrency Equatable` tells the compiler that `Equatable` itself "should" be `MainActor`-isolated but hasn't been updated yet — which is backwards for `Equatable` (SRC: src-50 §But it's ... kinda weird?)
- Solution 3 (isolated conformance, Swift 6.2+): write `extension ImageModel: @MainActor Equatable { ... }` to constrain the conformance to a particular global actor — the type is `Equatable` only in that isolation context (SRC: src-50 §Isolated Conformances)
- Isolated conformances are like defining a new, special variant of the protocol in line at the conformance declaration site; the compiler and runtime are deeply aware of this, which matters especially for generic code and library code (SRC: src-50 §Isolated Conformances)
- Solution 4 (implicit isolated conformance): with `InferIsolatedConformances: enabled`, you just write `extension ImageModel: Equatable { ... }` on a `@MainActor` type and the isolated conformance is inferred (SRC: src-50 §Implicit too)
- Solution 5 (no isolation at all / "Non-Sendable First"): mark the type itself `nonisolated` (drop `@MainActor`); since `==` wants nonisolated and the type is nonisolated, the conformance just works regardless of `default-isolation` and `InferIsolatedConformances` settings (SRC: src-50 §No isolation at all!)
- A `nonisolated` non-`Sendable` class created on the `MainActor` (e.g. via `@State` in a SwiftUI `View`) becomes "stuck" on the `MainActor` because the compiler will not permit a non-`Sendable` type to leave an isolated context — providing thread-safety without hard-coding isolation into the type (SRC: src-50 §Sneak peek: Non-Sendable First Design)
- Non-`Sendable` first design also makes a type more flexible: it can be used from any actor, since isolation is not baked into the type, and entire networks of objects can use this approach (SRC: src-50 §Sneak peek: Non-Sendable First Design)
- Author's preferred ordering of options: nonisolated type → isolated conformance → preconcurrency conformance → `nonisolated`-`assumeIsolated` (SRC: src-50 §I told you so)
- For globally-actor-isolated types, an isolated conformance is usually the right choice — but not always, since some systems are incompatible with isolated conformances (SRC: src-50 §I told you so)

## Code examples

```swift
// From src-50 §Equality
// default-isolation: MainActor
// InferIsolatedConformances: enabled

@Observable
class ImageModel {
    private var state: Bool = true

    var imageName: String {
        state ? "star" : "star.fill"
    }

    func toggle() {
        state.toggle()
    }
}

extension ImageModel: Equatable {
    static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        lhs.state == rhs.state
    }
}
```

```swift
// From src-50 §Is all well?
// default-isolation: nonisolated
// InferIsolatedConformances: disabled

@MainActor @Observable
class ImageModel {
    // ...
}

extension ImageModel: Equatable {
    static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        lhs.state == rhs.state
    }
}
// Error: Conformance of 'ImageModel' to protocol 'Equatable'
// crosses into main actor-isolated code and can cause data races
```

```swift
// From src-50 §Nonisolated protocols
// Equatable made explicit about its nonisolated requirement
public protocol Equatable {
    nonisolated static func == (lhs: Self, rhs: Self) -> Bool
}
```

```swift
// From src-50 §Dynamic isolation
extension ImageModel: Equatable {
    nonisolated static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        MainActor.assumeIsolated {
            lhs.state == rhs.state
        }
    }
}
```

```swift
// From src-50 §Preconcurrency conformance
extension ImageModel: @preconcurrency Equatable {
    static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        lhs.state == rhs.state
    }
}
```

```swift
// From src-50 §Isolated Conformances
// default-isolation: nonisolated
// InferIsolatedConformances: disabled

@MainActor @Observable
class ImageModel {
    // ...
}

extension ImageModel: @MainActor Equatable {
    static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        lhs.state == rhs.state
    }
}
```

```swift
// From src-50 §Implicit too
// default-isolation: nonisolated
// InferIsolatedConformances: enabled

@MainActor @Observable
class ImageModel {
    // ...
}

extension ImageModel: Equatable {
    static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        lhs.state == rhs.state
    }
}
```

```swift
// From src-50 §No isolation at all!
// default-isolation: doesn't matter!
// InferIsolatedConformances: doesn't matter!

@Observable
nonisolated class ImageModel {
    private var state: Bool = true

    var imageName: String {
        state ? "star" : "star.fill"
    }

    func toggle() {
        state.toggle()
    }
}

extension ImageModel: Equatable {
    static func == (lhs: ImageModel, rhs: ImageModel) -> Bool {
        lhs.state == rhs.state
    }
}
```

## Caveats and pitfalls

- "As of Swift 6.2, the meaning of code can potentially be ambiguous without also knowing compiler settings." (SRC: src-50 §Getting set up)
- The `nonisolated`-`assumeIsolated` approach is verbose, especially for protocols with many requirements (SRC: src-50 §The downsides)
- "Being a `nonisolated` function, the compiler will be perfectly happy with you calling `==` off the `MainActor`. That will crash." (SRC: src-50 §The downsides)
- "As far as the compiler is concerned, there is an actor boundary both going into and returning from `assumeIsolated`. This means you cannot work with non-`Sendable` data here and that can be an enormous pain." (SRC: src-50 §The downsides)
- "There's nothing 'preconcurrency' about `Equatable`, and it definitely should not actually only work for `MainActor` types." — preconcurrency conformance is semantically backwards for protocols like `Equatable` (SRC: src-50 §But it's ... kinda weird?)
- "Not all protocols are compatible with [isolated conformances]. Some protocols have concurrent behaviors in their nature and cannot handle being constrained to a single global actor like this." (SRC: src-50 §Isolated Conformances)
- Implicit isolated conformances make the surprises worse: incompatibility problems become more surprising when the conformance isolation is inferred (SRC: src-50 §Implicit too)
- Isolated conformances are not a magic bullet, and neither is `MainActor`-by-default (SRC: src-50 §Implicit too)
- "Non-`Sendable` types can be extraordinarily difficult to use if they themselves need to make use of concurrency features internally. `NonisolatedNonsendingByDefault` helps a lot here, but there can still some very challenging aspects." (SRC: src-50 §Sneak peek: Non-Sendable First Design)
- "There's really no possible 'best practice'. You need to understand the situation and options to pick something appropriate, as they all come with trade-offs." (SRC: src-50 §I told you so)
- Preconcurrency conformance is "immune to most (possibly all?) of the compatibility issues with isolated conformances, at the cost of some compile-time safety" (SRC: src-50 §I told you so)
- `nonisolated`-`assumeIsolated` still has a niche: it works with non-global-actor types, where isolated conformances do not apply (SRC: src-50 §I told you so)

## Related claims worth verifying

- SE-0423 and SE-0470 are the evolution proposals targeting protocol conformance isolation mismatches (SRC: src-50 §Nonisolated protocols). Likely needs another source for proposal details.
- `SendableMetatype` is the underlying type system concept that supports compiler/runtime awareness of isolated conformances, especially for generic code (SRC: src-50 §Isolated Conformances). Likely needs another source for definition and semantics.
- `NonisolatedNonsendingByDefault` is one of the two flags toggled by "Approachable Concurrency" in Swift 6 mode and helps non-`Sendable` types that need internal concurrency features (SRC: src-50 §"Approachable Concurrency", §Sneak peek: Non-Sendable First Design). Likely needs another source for full semantics.
- "Non-Sendable First Design" as a broader strategy/pattern is referenced but not fully defined in this article (SRC: src-50 §Sneak peek: Non-Sendable First Design). Author indicates a dedicated post exists.
