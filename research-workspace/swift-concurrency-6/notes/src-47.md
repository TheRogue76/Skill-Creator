---
id: src-47
url: https://www.massicotte.org/concurrency-glossary/
title: A Swift Concurrency Glossary
author: Matt Massicotte
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "`actor`
> - Type: Keyword
> - Usage: Defines a new reference type that protects mutable state
> - Introduced: SE-0306 Actors"
> (SRC: src-47 §`actor`)

> "`Actor`
> - Type: Protocol
> - Usage: A protocol which all actor types conform to
> - Introduced: SE-0306 Actors"
> (SRC: src-47 §`Actor`)

> "`async`
> - Type: keyword
> - Usage: Applied to a function signature so it can be used with `await`
> - Introduced: SE-0296 Async/await"
> (SRC: src-47 §`async`)

> "`AsyncSequence`
> - Type: Protocol
> - Usage: A series of value that are produced over time
> - Introduced: SE-0298 Async/Await: Sequences"
> (SRC: src-47 §`AsyncSequence`)

> "`async let`
> - Type: Flow Control
> - Usage: Convenient shortcut to wrap work in a new Task
> - Introduced: SE-03017 `async let` bindings"
> (SRC: src-47 §`async let`)

> "`await`
> - Type: keyword
> - Usage: Marks a suspension point that allows an async function to execute
> - Introduced: SE-0296 Async/await"
> (SRC: src-47 §`await`)

> "`@concurrent`
> - Type: annotation
> - Usage: Causes an async function to run on the global executor
> - Introduced: SE-0461 Run nonisolated async functions on the caller's actor by default"
> (SRC: src-47 §`@concurrent`)

> "Continuations
> - Type: Type
> - Usage: Makes it possible to wrap up callback-based code so it can be used with `await`
> - Introduced: SE-0300 Continuations for interfacing async tasks with synchronous code"
> (SRC: src-47 §Continuations)

> "Default Isolation
> - Type: Concept
> - Usage: Control the implicit default isolation
> - Introduced: SE-0466 Control default actor isolation inference"
> (SRC: src-47 §Default Isolation)

> "`Executor`
> - Type: Protocol
> - Usage: An API for expressing how actors execute code
> - Introduced: SE-0304 Structured concurrency"
> (SRC: src-47 §`Executor`)

> "`for-await`
> - Type: Flow Control
> - Usage: Get the values from an `AsyncSequence`
> - Introduced: SE-0298 Async/Await: Sequences"
> (SRC: src-47 §`for-await`)

> "`@globalActor`
> - Type: annotation
> - Usage: Marks an actor type as global, allowing it to be used as a global actor annotation
> - Introduced: SE-0316 Global actors"
> (SRC: src-47 §`@globalActor`)

> "Global Executor
> - Type: concept
> - Usage: The executor that runs concurrent code
> - Introduced: SE-0338 Clarify the Execution of Non-Actor-Isolated Async Functions"
> (SRC: src-47 §Global Executor)

> "`isolated`
> - Type: keyword
> - Usage: Defines static isolation via a parameter of a function
> - Introduced: SE-0313 Improved control over actor isolation"
> (SRC: src-47 §`isolated`)

> "`@isolated(any)`
> - Type: annotation
> - Usage: Makes it possible to inspect a function's static isolation at runtime
> - Introduced: SE-0431 `@isolated(any)` Function Types"
> (SRC: src-47 §`@isolated(any)`)

> "isolation
> - Type: concept
> - Usage: The form of thread-safety that an actor type provides
> - Introduced: SE-0306 Actors"
> (SRC: src-47 §isolation)

> "`#isolation`
> - Type: expression macro
> - Usage: Returns the static isolation as `(any Actor)?`
> - Introduced: SE-0420 Inheritance of actor isolation"
> (SRC: src-47 §`#isolation`)

> "`@_inheritActorContext`
> - Type: parameter annotation
> - Usage: Applies isolation inheritance to a closure parameter
> - Introduced: ?"
> (SRC: src-47 §`@_inheritActorContext`)

> "`@MainActor`
> - Type: annotation
> - Usage: The global actor annotation for the `MainActor` type
> - Introduced: SE-0316 Global actors"
> (SRC: src-47 §`@MainActor`)

> "`nonisolated`
> - Type: keyword
> - Usage: Explicitly turn off actor isolation for a declaration
> - Introduced: SE-0313 Improved control over actor isolation"
> (SRC: src-47 §`nonisolated`)

> "`nonisolated(nonsending)`
> - Type: annotation
> - Usage: Causes an async function to inherit the caller's isolation
> - Introduced: SE-0461 Run nonisolated async functions on the caller's actor by default"
> (SRC: src-47 §`nonisolated(nonsending)`)

> "`nonisolated(unsafe)`
> - Type: annotation
> - Usage: Opts a declaration out of Sendable checking
> - Introduced: SE-0306 Actors"
> (SRC: src-47 §`nonisolated(unsafe)`)

> "`@preconcurrency`
> - Type: attribute
> - Usage: Multiple, all around how code built for Swift 6 interacts with code that has not
> - Introduced: SE-0337 Incremental migration to concurrency checking, SE-0423: Dynamic actor isolation enforcement from non-strict-concurrency contexts"
> (SRC: src-47 §`@preconcurrency`)

> "Region-Based Isolation
> - Type: concept
> - Usage: Allows the compiler to relax `Sendable` checking in specific circumstances
> - Introduced: SE-0414 Region-based Isolation"
> (SRC: src-47 §Region-Based Isolation)

> "`Sendable`
> - Type: Protocol
> - Usage: A marker protocol that indicates a type can be safely used from any isolation, including none at all
> - Introduced: SE-0302 Sendable and `@Sendable` closures"
> (SRC: src-47 §`Sendable`)

> "`SendableMetatype`
> - Type: Protocol
> - Usage: A marker protocol that indicates a metatype can be safely used from any isolation
> - Introduced: SE-0470 Global-actor isolated conformances"
> (SRC: src-47 §`SendableMetatype`)

> "`@Sendable`
> - Type: Attribute
> - Usage: Functions cannot conform to protocols, so an attribute is required to express the same concept
> - Introduced: SE-0302 Sendable and `@Sendable` closures"
> (SRC: src-47 §`@Sendable`)

> "`sending`
> - Type: Keyword
> - Usage: Express the concurrent usage of parameters and return values into the type system
> - Introduced: SE-0430 `sending` parameter and result values"
> (SRC: src-47 §`sending`)

> "`Task`
> - Type: Type
> - Usage: Creates a new top-level context to run async code
> - Introduced: SE-0304 Structured concurrency"
> (SRC: src-47 §`Task`)

> "`TaskGroup`
> - Type: Type
> - Usage: An API to work with an arbitrary number of child tasks
> - Introduced: SE-0304 Structured concurrency"
> (SRC: src-47 §`TaskGroup`)

> "`TaskLocal`
> - Type: Type
> - Usage: A mechanism for making values available across the current task
> - Introduced: SE-0311 Task Local Values"
> (SRC: src-47 §`TaskLocal`)

> "`@unchecked`
> - Type: Annotation
> - Usage: Disables compiler checks for a `Sendable` conformance
> - Introduced: SE-0302 Sendable and `@Sendable` closures"
> (SRC: src-47 §`@unchecked`)

## Behaviors and patterns

- Actors are the thing that define a unit of isolation; they are easy to make, but require a fair bit of understanding and practice to use successfully (SRC: src-47 §`actor`).
- The `Actor` protocol is "kinda like `AnyObject`, but only for actor types"; rarely needed aside from making isolated parameters (SRC: src-47 §`Actor`).
- The `async` keyword "marks an 'effect' on a function, allowing it to use `await` internally and also be itself awaited" (SRC: src-47 §`async`).
- `AsyncSequence` describes a sequence whose values may only be available at some point in the future (SRC: src-47 §`AsyncSequence`).
- `async let` provides a way to begin some work asynchronously without needing to await immediately; particularly useful for managing slow, synchronous work (SRC: src-47 §`async let`).
- At an `await` suspension point, "the actor executing code can change" (SRC: src-47 §`await`).
- As of Swift 6.2, you can opt into nonisolated async functions inheriting the calling isolation; `@concurrent` gives a settings-independent way to ensure a function never runs on an actor (SRC: src-47 §`@concurrent`).
- Continuations are a suite of APIs that allows expressing callback/closure-based asynchronous execution in terms of async functions (SRC: src-47 §Continuations).
- All declarations have a well-defined static isolation, which means a default is required; this was always `nonisolated` up to Swift 6.2, where the default could be changed to `MainActor`. "you cannot understand the semantics of Swift code without knowing the value of this setting" (SRC: src-47 §Default Isolation).
- Default Isolation introduced "a formal language dialect" (SRC: src-47 §Default Isolation).
- Executor APIs control and interact with the underlying mechanisms an actor uses to run code; rarely required for day-to-day Swift, present for advanced use and performance (SRC: src-47 §`Executor`).
- `for-await` retrieves values in an `AsyncSequence` via a control structure resembling a traditional for loop (SRC: src-47 §`for-await`).
- A global actor's type name can be referenced in annotation form and used to apply static isolation (SRC: src-47 §`@globalActor`).
- Actors run code they isolate on their executor; the global executor runs code not isolated to any actor and "is not serial and can run more than one thing simultaneously"; you get code on it via `async let`, `TaskGroup`, and `@concurrent` (SRC: src-47 §Global Executor).
- There are four ways to define isolation statically; `isolated` is the most powerful and complex and is essential to integrate concurrency into non-`Sendable` types (SRC: src-47 §`isolated`).
- `@isolated(any)` is for rare cases of inspecting the static isolation of a function passed around as a variable; usually combined with `@_inheritActorContext` (SRC: src-47 §`@isolated(any)`).
- "Isolation is this abstraction over ways to make things thread-safe. Actors are the things that implement that safety, perhaps via a serial queue." (SRC: src-47 §isolation).
- `#isolation` is useful when using an isolated parameter, and handy "for printing out what the compiler thinks the isolation is at a specific point" (SRC: src-47 §`#isolation`).
- `@_inheritActorContext` matches the semantics of `Task` so a closure can maintain the same isolation as where it was formed; usually goes together with `@isolated(any)` (SRC: src-47 §`@_inheritActorContext`).
- `@MainActor` is how you reference the shared `MainActor` instance (SRC: src-47 §`@MainActor`).
- `nonisolated` is "a handy way to hop off an actor to run some code in the background" (SRC: src-47 §`nonisolated`).
- `nonisolated(nonsending)` is "a very powerful technique for avoiding the need for Sendable types" — a settings-independent way to make a function inherit the caller's isolation; addresses a similar problem to `@concurrent` but from the other direction (SRC: src-47 §`nonisolated(nonsending)`).
- `nonisolated(unsafe)` is "a much less-error-prone tool than `@unchecked Sendable` or a preconcurrency import" for opting a declaration out of the compiler's isolation checks (SRC: src-47 §`nonisolated(unsafe)`).
- `@preconcurrency` is needed when consuming APIs written before Swift 6, or when making APIs that need to remain compatible with Swift 5 mode (SRC: src-47 §`@preconcurrency`).
- Region-Based Isolation is "a code-flow analysis system that allows the compiler to prove that even if a type is not `Sendable`, a specific usage pattern may still always be safe"; it can really only work within the scope of a single function body, but the `sending` keyword makes it more powerful (SRC: src-47 §Region-Based Isolation).
- `Sendable` provides a way to encode the thread-safety of a type into the type system (SRC: src-47 §`Sendable`).
- Prior to Swift 6.2, all types were `Sendable` and the `SendableMetatype` concept wasn't required; isolated conformances brought extra complexity that required the new protocol (SRC: src-47 §`SendableMetatype`).
- `@Sendable` exists because functions cannot conform to protocols; it's "exactly the same thing as `Sendable`, but for function types" (SRC: src-47 §`@Sendable`).
- `sending` is used "Sometimes `Sendable`/`@Sendable` is too difficult or just unnecessarily restrictive"; it relaxes some constraints by encoding a strict promise about value behavior into function signatures (SRC: src-47 §`sending`).
- For async functions, you usually start via a `Task`; the type comes with features like cancellation and accessing results (SRC: src-47 §`Task`).
- `TaskGroup` manages and controls multiple child `Task` instances, useful for problems like running many things simultaneously (SRC: src-47 §`TaskGroup`).
- `TaskLocal` is "kind of like the analog of thread-local values, but for tasks" — an advanced tool with many clever/tricky uses (SRC: src-47 §`TaskLocal`).
- `@unchecked Sendable` is for cases where thread-safety is implemented via mechanisms that don't support Swift's compiler-based checking (SRC: src-47 §`@unchecked`).

## Caveats and pitfalls

- "by no means do you need to understand everything here to use Swift Concurrency successfully"
  (SRC: src-47 §intro).
- Actors "require a fair bit of understanding and practice to use successfully"
  (SRC: src-47 §`actor`).
- `async let` "Does come with some subtly" (sic)
  (SRC: src-47 §`async let`).
- With Swift 6.2's caller-isolation default for nonisolated async functions, "you now cannot use that to run functions in the background" — `@concurrent` is the settings-independent escape
  (SRC: src-47 §`@concurrent`).
- Default Isolation "introduced a formal language dialect: you cannot understand the semantics of Swift code without knowing the value of this setting"
  (SRC: src-47 §Default Isolation).
- `nonisolated(unsafe)` is "a much less-error-prone tool than `@unchecked Sendable` or a preconcurrency import"
  (SRC: src-47 §`nonisolated(unsafe)`).
- Region-Based Isolation "can really only work within the scope of a single function body"
  (SRC: src-47 §Region-Based Isolation).

## Related claims worth verifying

- `@_inheritActorContext` introduction proposal listed as "?"; "There is a proposal floating around that will formalize this one" (SRC: src-47 §`@_inheritActorContext`). Likely needs another source.
- Author references separate posts on how/when to use an actor, on `isolated` with non-Sendable types, on `@isolated(any)`, on `#isolation`, on `@preconcurrency`, on Region-Based Isolation, on `sending`, and on `Sendable`'s general idea — none included in this glossary entry (SRC: src-47 §various). Likely needs another source for depth on those topics.
- Mentions "work going on to simplify this area" for `isolated` (SRC: src-47 §`isolated`). Likely needs another source.
