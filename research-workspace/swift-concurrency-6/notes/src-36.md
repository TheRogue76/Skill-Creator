---
id: src-36
url: https://www.donnywals.com/how-to-plan-a-migration-to-swift-6/
title: How to plan a migration to Swift 6
author: Donny Wals
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

- Migrating to Swift 6 for many apps is "going to be a very slow and lengthy process and it's really a process that you don't want to rush" (SRC: src-36 §Intro).
- Swift concurrency is, by design, going to introduce a lot of concurrency into your app where you may not actually need all of it (SRC: src-36 §Taking an initial inventory).
- Every nonisolated async function you write will, by default, run on a background thread (SRC: src-36 §Taking an initial inventory).

## Behaviors and patterns

### Taking an initial inventory

- Before migrating, take inventory of the codebase: how modularized it is, which dependencies it has, and how much concurrency you currently use (SRC: src-36 §Taking an initial inventory).
- Find out how often you explicitly leave the main thread, and how much of your code runs on the main thread (SRC: src-36 §Taking an initial inventory).
- Assess your team: how up-to-date and comfortable they are with Swift Concurrency, since the entire team will need to work in the Swift 6 codebase (SRC: src-36 §Taking an initial inventory).
- Understand how much concurrency you actually need before adopting Swift Concurrency (SRC: src-36 §Taking an initial inventory).
- Example: a view -> view model -> networking layer pattern typically already does most work on the main thread, with networking callbacks running on a background thread, then returning to the main thread for UI updates — in this scenario you don't need concurrency beyond what URLSession provides (SRC: src-36 §Taking an initial inventory).
- If you've already adopted async/await, you probably have more concurrency than you actually need; you'll most likely want to explicitly isolate some work to the main actor (SRC: src-36 §Taking an initial inventory).
- Understanding how coupled your codebase is matters: more coupling and less modularization means more migration complexity (SRC: src-36 §Taking an initial inventory).

### Modularizing your codebase

- When migrating to Swift 6, objects passed between parts of your code force migration of dependencies — introducing concurrency in one part forces migrating anything that depends on it (SRC: src-36 §Modularizing your codebase).
- A modularized codebase lets you migrate component by component over time rather than all at once (SRC: src-36 §Modularizing your codebase).
- Use `@preconcurrency` so your app can still use Swift 6 modules without isolation/sendability warnings until the app itself opts in to strict concurrency (SRC: src-36 §Modularizing your codebase).
- Modularization is optional — small codebases need not modularize, but smaller components make migration easier (SRC: src-36 §Modularizing your codebase).

### Turning on strict concurrency checks

- Before turning on Swift 6 language mode, it is recommended to first turn on strict concurrency checking for the modules you want to migrate (SRC: src-36 §Turning on strict concurrency checks).
- Strict concurrency checks can be enabled for both SPM packages and Xcode app targets (SRC: src-36 §Turning on strict concurrency checks).
- Recommendation: enable strict concurrency checks on a module-by-module basis (SRC: src-36 §Turning on strict concurrency checks).
- Turning on strict concurrency for only one module lets you refactor that package without forcing the app to opt into all sendability/isolation checks for that package (SRC: src-36 §Turning on strict concurrency checks).
- Migrating one package at a time keeps reasoning scoped to smaller pieces of code (SRC: src-36 §Turning on strict concurrency checks).
- Expect a flood of warnings (e.g., main-actor isolated objects passed to sendable closures); resolve all warnings before turning on Swift 6 language mode (SRC: src-36 §Turning on strict concurrency checks).
- Making the compiler happy is sometimes not enough — you must reason about the intent of the code (SRC: src-36 §Turning on strict concurrency checks).

### Ensuring your team has all the knowledge they need

- A common failure mode: a small "expert" team learns the technology, then the rest of the team is forced to learn on the job and breaks down because they need full understanding before they can effectively learn (SRC: src-36 §Ensuring your team has all the knowledge they need).
- Recommendation: use workshops, books, courses, or other resources to teach the whole team before migration (SRC: src-36 §Ensuring your team has all the knowledge they need).
- Writing async/await functions is relatively easy, but understanding what actually happens is required for going all-in on strict concurrency (SRC: src-36 §Ensuring your team has all the knowledge they need).

### Migrating from the outside in

- Once back-end packages are refactored, work on the app target — migrating from the outside (view layer) inward is recommended (SRC: src-36 §Migrating from the outside in).
- You can also migrate inside-out; the choice depends on where you want to start (SRC: src-36 §Migrating from the outside in).
- Starting in the view layer helps determine where to leave or stay on the main actor (SRC: src-36 §Migrating from the outside in).
- For MVVM: if a view model historically ran on the main thread, keep it that way by applying a `@MainActor` annotation to the view-model class (SRC: src-36 §Migrating from the outside in).
- Annotating view models with `@MainActor` is not a hack — it ensures you're not switching isolation contexts all the time (SRC: src-36 §Migrating from the outside in).
- Apple is even considering introducing a language mode where everything is on the main actor by default (SRC: src-36 §Migrating from the outside in).
- Sendability problems can be solved with actors, but making things actors is usually not what you want — especially for models (SRC: src-36 §Migrating from the outside in).
- Introduce actors when dealing with reference types that have mutable state and are used across multiple isolation contexts (SRC: src-36 §Migrating from the outside in).
- Introducing isolation contexts and concurrency adds complexity to the codebase; limit concurrency in app code (SRC: src-36 §Migrating from the outside in).

## Code examples

```swift
// From src-36 §Turning on strict concurrency checks
// Original: callback-based, kicks off network calls concurrently
func loadPages() {
    for page in 0..<10 {
        loadPage(page) { result in
            // use result
        }
    }
}
```

```swift
// From src-36 §Turning on strict concurrency checks
// Naive async/await migration — semantics changed: serial, awaits each call
func loadPages() async throws {
    for page in 0..<10 {
        let result = try await loadPage(page)
        // use result
    }
}
```

- To preserve original concurrent semantics in the async version, use unstructured tasks for each network call, or use a task group to kick them off in parallel (SRC: src-36 §Turning on strict concurrency checks).
- Using a task group changes function behavior because the function must wait for the group to complete, unlike unstructured tasks (SRC: src-36 §Turning on strict concurrency checks).
- This refactor requires understanding structured concurrency and when unstructured tasks make sense (SRC: src-36 §Turning on strict concurrency checks).

## Caveats and pitfalls

- "Migrating to Swift 6 definitely comes with its dangers and uncertainties" — migrating all at once is a huge refactor touching almost every object (SRC: src-36 §Pitfalls, caveats, and dangers).
- Introducing actors where they don't belong makes everything in your code concurrent, since interacting with actors is asynchronous (SRC: src-36 §Pitfalls, caveats, and dangers).
- Without following the recommended steps, you'll have async functions everywhere — some main-actor isolated, most non-isolated by default (so they can run anywhere) (SRC: src-36 §Pitfalls, caveats, and dangers).
- Passing models between view, view model, and other places when isolation contexts are skipped triggers compiler complaints in many cases — frustrating because the cause isn't obvious (SRC: src-36 §Pitfalls, caveats, and dangers).
- Not all of Apple's code is Swift 6 compatible/friendly; expect to write workarounds for things like `CLLocationManagerDelegate` and other Apple framework objects (SRC: src-36 §Pitfalls, caveats, and dangers).
- "We need Apple to work on their code and their annotations to make sure that we can adopt Swift 6 with full confidence" (SRC: src-36 §Pitfalls, caveats, and dangers).
- Apple itself acknowledges Swift 6 is "really not in the place where they want it to be for general adoption" (SRC: src-36 §Pitfalls, caveats, and dangers).
- Things may change in upcoming Swift versions ("months, not years"); if unwilling to deal with churn, prefer strict concurrency over going all-in on Swift 6 (SRC: src-36 §Pitfalls, caveats, and dangers).
- Author's overall recommendation in summary: "sticking with the Swift 5 language mode and going for strict concurrency is probably your safest bet" — code may not be fully Swift 6 compliant but still compiles even with warnings (SRC: src-36 §In Summary).
- The author is "not even sure that migrating to Swift 6 should be one of your primary goals at this point in time" (SRC: src-36 §In Summary).

## Related claims worth verifying

- `@preconcurrency` mechanics and exact effect on cross-module sendability/isolation warnings (SRC: src-36 §Modularizing your codebase). Likely needs another source.
- Apple's potential future "everything on the main actor by default" language mode (SRC: src-36 §Migrating from the outside in). Likely needs another source (e.g., Approachable Concurrency / SE proposals).
- Specific workarounds for `CLLocationManagerDelegate` under Swift 6 (SRC: src-36 §Pitfalls, caveats, and dangers). Likely needs another source.
