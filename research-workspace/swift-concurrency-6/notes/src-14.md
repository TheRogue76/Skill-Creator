---
id: src-14
url: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0461-async-function-isolation.md
title: "SE-0461: Run nonisolated async functions on the caller's actor"
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "This proposal changes the behavior of nonisolated async functions to run on the caller's actor by default, and introduces an explicit way to state that an async function always switches off of an actor to run."
> (SRC: src-14 §Introduction)

> "Async functions annotated with `nonisolated(nonsending)` will always run on the caller's actor"
> (SRC: src-14 §`nonisolated(nonsending)` functions)

> "Async functions can be declared to always switch off of an actor to run using the `@concurrent` attribute"
> (SRC: src-14 §`@concurrent` functions)

- Status: Implemented (Swift 6.2); Upcoming Feature Flag is `NonisolatedNonsendingByDefault`; previous proposal is SE-0338 (SRC: src-14 §Header).
- Vision document: "Improving the approachability of data-race safety" (SRC: src-14 §Header).
- `@concurrent` is the current default for nonisolated async functions; `nonisolated(nonsending)` becomes the default when the `NonisolatedNonsendingByDefault` upcoming feature is enabled (SRC: src-14 §Proposed solution).

## Behaviors and patterns

### Motivation — current behavior under SE-0338

- SE-0338 specifies that nonisolated async functions never run on an actor's executor; the design was made to prevent unnecessary serialization and contention for the actor by switching off of the actor (SRC: src-14 §Motivation).
- This behavior frees the actor to make forward progress on other work and is "especially important for preventing unexpected overhang on the main actor" (SRC: src-14 §Motivation).
- "`nonisolated` is difficult to understand": there is a semantic difference between nonisolated synchronous and asynchronous functions — nonisolated synchronous functions always run on the caller's actor, while nonisolated async functions always switch off of the caller's actor (SRC: src-14 §Motivation).
- Sendable checking applies to arguments and results of nonisolated async functions, but not nonisolated synchronous functions (SRC: src-14 §Motivation).
- A call to `performAsync` on a non-Sendable type from inside an actor produces a data-race safety error because the call leaves the actor; freeing the actor to run other tasks that can access the non-Sendable value `x` concurrently risks a data race (SRC: src-14 §Motivation).
- "Async functions that run on the caller's actor are difficult to express." It can be done with `isolation: isolated (any Actor)? = #isolation`, but this is "onerous boilerplate" and the default argument is lost when the method is used in a higher-order manner (SRC: src-14 §Motivation).
- "It's easy to write invalid async APIs." Library authors commonly mistakenly vend such APIs, because the data-race safety error only manifests when calling the API from an actor; the concurrency library itself made this mistake and many APIs transitioned to use isolated parameters (e.g., SE-0421) (SRC: src-14 §Motivation).
- "It's difficult to write higher-order async APIs." A `with`-style async API has no way to specify that an async `body` parameter should also run in the caller's context; the compiler treats the async function parameter as switching off the actor and requires sendable checking on arguments and results (SRC: src-14 §Motivation).
- In most cases the call doesn't cross an isolation boundary at runtime because the function type is not `@Sendable`, so calling from an actor-isolated context with a trailing closure treats the closure as isolated to the same actor; nevertheless the sendable checking is "often a source of false positives" (SRC: src-14 §Motivation).
- The checking can't just be eliminated, because it's valid to pass a nonisolated async function that will switch off the actor to run, which would lead to a data race if actor-isolated state is passed to `body` (SRC: src-14 §Motivation).
- "the default isolation rules are too complicated" (SRC: src-14 §Motivation).

### Proposed behavior

- The proposal changes execution semantics of nonisolated async functions to "always run on the caller's actor by default"; nonisolated functions will then have consistent execution semantics regardless of sync vs. async (SRC: src-14 §Proposed solution).
- The change is gated behind the `NonisolatedNonsendingByDefault` upcoming feature flag because it can change behavior of existing code (SRC: src-14 §Proposed solution).
- New syntax can be used to explicitly specify execution semantics in any language mode: `nonisolated(nonsending)` and `@concurrent` (SRC: src-14 §Proposed solution).
- A new `nonsending` argument written with `nonisolated` indicates that "by default, the argument and result values are not sent over an isolation boundary when the function is called" (SRC: src-14 §Proposed solution).
- `@concurrent` is "an explicit spelling for the behavior of async functions in language modes <= Swift 6"; it indicates that calling the function "always switches off of an actor to run, so the function will run concurrently with other tasks on the caller's actor" (SRC: src-14 §Proposed solution).

### `nonisolated(nonsending)` semantics

- A call to a `nonisolated(nonsending)` async method on a non-Sendable instance from within an actor "continues running on the `self` actor instance"; the non-Sendable value does not leave the actor, so arguments are not sent across an isolation boundary (SRC: src-14 §`nonisolated(nonsending)` functions).
- The behavior is "accomplished by implicitly passing an optional actor parameter to the async function. The function will run on this actor's executor." (SRC: src-14 §`nonisolated(nonsending)` functions).
- "The type of an `nonisolated(nonsending)` function declaration is an `nonisolated(nonsending)` function type." (SRC: src-14 §`nonisolated(nonsending)` functions).
- Calls of a `nonisolated(nonsending)` closure from a `@MainActor`-isolated context run on the main actor, because the closure is `nonisolated(nonsending)` and the caller is main-actor isolated (SRC: src-14 §`nonisolated(nonsending)` functions).

### `@concurrent` semantics

- `@concurrent` implies `nonisolated` isolation; it's optional to also write an explicit `nonisolated` modifier together with `@concurrent` (SRC: src-14 §`@concurrent` functions).
- It is an error to use `@concurrent` with isolation other than `nonisolated`, including global actors, isolated parameters, and `@isolated(any)` (SRC: src-14 §`@concurrent` functions).
- Inside a `@concurrent` actor method, "cannot access 'value' or other actor-isolated state" (SRC: src-14 §`@concurrent` functions).
- Errors enumerated:
  - "global function 'runsOnMainActor()' has multiple actor-isolation attributes (@MainActor and @concurrent)" (SRC: src-14 §`@concurrent` functions).
  - "cannot use @concurrent on global function 'runsSomewhere(isolation:)' because it has an isolated parameter: 'isolation'" (SRC: src-14 §`@concurrent` functions).
  - "cannot use '@concurrent' together with '@isolated(any)'" (SRC: src-14 §`@concurrent` functions).
- "`@concurrent` can be used together with `@Sendable` or `sending`." (SRC: src-14 §`@concurrent` functions).
- "`@concurrent` cannot be applied to synchronous functions. This is an artificial limitation that could later be lifted if use cases arise." (SRC: src-14 §`@concurrent` functions).
- "The type of an `@concurrent` function declaration is an `@concurrent` function type." (SRC: src-14 §`@concurrent` functions).
- When an `@concurrent` function is called from a context that can run on an actor (including `nonisolated(nonsending)` or actor-isolated functions), sendable checking is performed on argument and result values: either the values must conform to `Sendable`, or they must be in a disconnected region so they can be sent outside the actor (SRC: src-14 §`@concurrent` functions).

### Semantic differences vs. synchronous nonisolated

- Unstructured tasks created in nonisolated functions never run on an actor unless explicitly specified; this applies to nonisolated synchronous functions, `nonisolated(nonsending)` async functions, and `@concurrent` async functions alike (SRC: src-14 §Task isolation inheritance).
- A `Task {}` started inside a `nonisolated(nonsending)` function does not run on the same actor as the enclosing function; capturing a non-Sendable value into the new task is an error because it could be used concurrently between the caller and the new task (SRC: src-14 §Task isolation inheritance).
- "This decision is deliberate to match the semantics of unstructured task creation in nonisolated synchronous functions." Unstructured task creation in methods with isolated parameters also do not inherit isolation if the isolated parameter is not explicitly captured (SRC: src-14 §Task isolation inheritance).
- In a `nonisolated` async function, `#isolation` expands to the implicit isolated parameter; the example program prints `Optional(Swift.MainActor)` when called from `@main` `static func main()` (SRC: src-14 §`#isolation` macro expansion).
- "this introduces a semantic difference compared to synchronous nonisolated functions, where there is no implicit isolated parameter and `#isolation` always expands to `nil`." A synchronous nonisolated `printIsolation()` called from a main-actor entry prints `nil` (SRC: src-14 §`#isolation` macro expansion).
- "In an `@concurrent` function, the `#isolation` macro expands to `nil`." (SRC: src-14 §`#isolation` macro expansion).

### Closure isolation inference (existing rules, restated)

- If no isolation is specified, the inferred isolation of a closure depends on (1) the isolation of the context where the closure is formed and (2) whether the contextual type is `@Sendable` or `sending` (SRC: src-14 §Isolation inference for closures).
- If the contextual type of the closure is neither `@Sendable` nor `sending`, the inferred isolation of the closure is the same as the enclosing context (SRC: src-14 §Isolation inference for closures).
- If the type is `@Sendable` or the closure is passed to a `sending` parameter, the closure is inferred to be `nonisolated` (SRC: src-14 §Isolation inference for closures).
- The closure is also inferred to be `nonisolated` if the enclosing context has an isolated parameter (including `self` in actor-isolated methods) and the closure does not explicitly capture the isolated parameter; this avoids implicitly capturing values invisible to the programmer because that can lead to reference cycles (SRC: src-14 §Isolation inference for closures).

### Function conversions

- Function conversions can change isolation; conceptually like a closure with the new isolation that calls the original function, asynchronously if necessary (SRC: src-14 §Function conversions).
- A function conversion that crosses an isolation boundary must only pass argument and result values that are `Sendable`; this is checked at the point of conversion (SRC: src-14 §Function conversions).
- Converting from an actor-isolated method like `MyActor.getState` to `nonisolated(nonsending) () async -> NotSendable` is invalid because the result type doesn't conform to `Sendable` and the result could be actor-isolated state; the nonisolated function could be called from anywhere (SRC: src-14 §Function conversions).
- A `nonisolated(nonsending)` function type can always be converted to an actor-isolated function type because the `nonisolated(nonsending)` function will simply run on the actor (SRC: src-14 §Function conversions).
- Conversion table: synchronous `nonisolated` and asynchronous `nonisolated(nonsending)` follow the same conversion rules and are both grouped as "Nonisolated"; the table enumerates whether each conversion crosses a boundary (SRC: src-14 §Function conversions).
- Specific entries: Nonisolated→Actor isolated (No), Nonisolated→`@isolated(any)` (No), Nonisolated→`@concurrent` (No); Actor isolated→Actor isolated (Yes), Actor isolated→`@isolated(any)` (No), Actor isolated→Nonisolated (Yes), Actor isolated→`@concurrent` (Yes); `@isolated(any)`→Actor isolated (Yes), `@isolated(any)`→Nonisolated (Yes), `@isolated(any)`→`@concurrent` (Yes); `@concurrent`→Actor isolated (Yes), `@concurrent`→`@isolated(any)` (No), `@concurrent`→Nonisolated (Yes) (SRC: src-14 §Function conversions).

### Non-`@Sendable` function conversions

- If a function type is not `@Sendable`, only one isolation domain can reference the function at a time, and calls may never happen concurrently; these rules are enforced through region isolation (SRC: src-14 §Non-`@Sendable` function conversions).
- When a non-`@Sendable` function is converted to an actor-isolated function, the function value itself is merged into the actor's region along with any non-Sendable captures (SRC: src-14 §Non-`@Sendable` function conversions).
- Converting a non-`@Sendable` function type to an actor-isolated one is invalid if the original function must leave the actor in order to be called (e.g., a `@concurrent () async -> Void` cannot be converted to `@MainActor () async -> Void`) (SRC: src-14 §Non-`@Sendable` function conversions).
- A conversion from an actor-isolated function type to a `nonisolated` function type generally crosses a boundary; however, if the conversion happens on the actor and the new function type is not `@Sendable`, the function must only be called from the actor — the conversion is allowed and the resulting function value is merged into the actor's region (SRC: src-14 §Non-`@Sendable` function conversions).

### Region isolation rules

- "`nonisolated(nonsending)` functions have the same region isolation rules as synchronous `nonisolated` functions." (SRC: src-14 §Region isolation rules).
- When calling a `nonisolated(nonsending)` function, all non-Sendable parameter and result values are merged into the same region, but they are only merged into the caller's actor region if one of those non-Sendable values is already in the actor's region (SRC: src-14 §Region isolation rules).
- This is safe because the implementation of e.g. `identity` can't access actor state unless isolated state is passed in; this code would be invalid if `identity` accepted an isolated parameter, because non-Sendable parameters and results would always be merged into the actor's region (SRC: src-14 §Region isolation rules).
- This proposal allows accessing `#isolation` in the implementation of a `nonisolated(nonsending)` function for the purpose of forwarding it to a method accepting `isolated (any Actor)?`; this is safe because the `Actor` protocol doesn't expose isolated state and dynamic casting won't yield a value the function is known to be isolated to (SRC: src-14 §Region isolation rules).

### Executor switching

- Async functions switch executors on entry and after any calls to other async functions; sync functions cannot switch executors — if a sync call crosses isolation, it must happen in an async context and the executor switch happens at the caller (SRC: src-14 §Executor switching).
- "`@concurrent` async functions switch to the generic executor, and all other async functions switch to the isolated actor's executor." (SRC: src-14 §Executor switching).
- "`nonisolated(nonsending)` functions will switch to the executor of the implicit actor parameter passed from the caller instead of switching to the generic executor" (SRC: src-14 §Executor switching).
- "For most calls, the switch upon entering the function will have no effect, because it's already running on the executor of the actor parameter." (SRC: src-14 §Executor switching).
- A task executor preference can still be used to configure where a nonisolated async function runs; however, if it was called from an actor with a custom executor, the task executor preference will not apply, otherwise it would risk a data race (the preference does not apply to actor-isolated methods with custom executors, and the nonisolated async method may be passed mutable state from the actor) (SRC: src-14 §Executor switching).

### Dynamic actor isolation APIs in async contexts

- Because nonisolated async functions may now execute on a specific actor at runtime, the `noasync` attribute will be removed from `assertIsolated`, `assumeIsolated`, and `preconditionIsolated` on `Actor` and `MainActor` (SRC: src-14 §Dynamic actor isolation APIs in async contexts).

### Import-as-async heuristic

- Nonisolated functions imported from Objective-C that match the SE-0297 import-as-async heuristic will implicitly be imported as `nonisolated(nonsending)` (SRC: src-14 §Import-as-async heuristic).
- Objective-C async functions already have bespoke code generation that continues running on the caller's actor to match the original completion-handler semantics; `nonisolated(nonsending)` better matches the semantics of these imported async functions (SRC: src-14 §Import-as-async heuristic).
- This change eliminates many existing data-race safety issues when calling async Objective-C methods from the main actor; because the runtime behavior is unchanged, this change is not gated behind the upcoming feature (SRC: src-14 §Import-as-async heuristic).

### Source compatibility

- Without the upcoming feature flag, the default for nonisolated async functions remains `@concurrent`; with the flag enabled, the default changes to `nonisolated(nonsending)` (SRC: src-14 §Source compatibility).
- The change has minor source-compatibility impact when an implementation calls an `@concurrent` function and passes non-Sendable state in the actor's region; it can also regress performance if a function relied on running off the main actor to maintain UI responsiveness (SRC: src-14 §Source compatibility).
- The change must be gated behind an upcoming feature flag; unlike most other upcoming features, this allows code that is valid both with and without the flag but means something different (SRC: src-14 §Source compatibility).
- SourceKit will surface the implicit `nonisolated(nonsending)` or `@concurrent` attribute for IDE features like Quick Help (Xcode) and Hover (VSCode); migration tooling will provide fix-its to preserve behavior by annotating nonisolated async functions with `@concurrent` (SRC: src-14 §Source compatibility).

### ABI compatibility

- Adopting "run on caller's actor" semantics for an existing nonisolated async function is an ABI change because the caller's actor must be passed as a parameter; tools may be offered to do this transformation automatically for resilient libraries (SRC: src-14 §ABI compatibility).
- The example pattern uses `@_alwaysEmitIntoClient` for the new implementation and a `@concurrent`/`@_silgen_name(...)`/`@usableFromInline` shim that preserves the original symbol so existing compiled callers continue running on the generic executor; this only works if the original function implementation can be made inlinable (SRC: src-14 §ABI compatibility).

### Implications on adoption

- "`nonisolated(nonsending)` functions must accept an implicit actor parameter. This means that adding `nonisolated(nonsending)` to a function that is actor-isolated, or changing a function from `@concurrent` to `nonisolated(nonsending)`, is not a resilient change." (SRC: src-14 §Implications on adoption).

## Code examples

```swift
// From src-14 §Motivation
class NotSendable {
  func performSync() { ... }
  func performAsync() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    x.performSync() // okay

    await x.performAsync() // error
  }
}
```

```swift
// From src-14 §Motivation — workaround using isolated parameter and #isolation default
class NotSendable {
  func performAsync(
    isolation: isolated (any Actor)? = #isolation
  ) async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.performAsync() // okay
  }
}
```

```swift
// From src-14 §Motivation — higher-order async with-style API
public struct Resource {
  internal init() {}
  internal mutating func close() async {}
}

public func withResource<Return>(
  isolation: isolated (any Actor)? = #isolation,
  _ body: (inout Resource) async -> Return
) async -> Return {
  var resource = Resource()
  let result = await body(&resource)
  await resource.close()
  return result
}
```

```swift
// From src-14 §Proposed solution — nonisolated(nonsending)
class NotSendable {
  nonisolated(nonsending)
  func performAsync() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.performAsync() // okay
  }
}
```

```swift
// From src-14 §Proposed solution — @concurrent
class NotSendable {
  @concurrent
  func alwaysSwitch() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.alwaysSwitch() // error
  }
}
```

```swift
// From src-14 §`nonisolated(nonsending)` functions — function type and Sendable closure
class NotSendable { ... }

@MainActor let global: NotSendable = .init()

nonisolated(nonsending)
func runOnActor(ns: NotSendable) async {}

@MainActor
func callSendableClosure() async {
  // the type of 'closure' is '@Sendable nonisolated(nonsending) (NotSendable) -> Void'
  let closure = runOnActor(ns:)

  let ns = NotSendable()
  await closure(ns) // okay
  await closure(global) // okay
}

callSendableClosure()
```

```swift
// From src-14 §`@concurrent` functions — error cases
actor MyActor {
  var value = 0

  // Okay to use `@concurrent` without `nonisolated`
  @concurrent
  func isolatedToSelf() async {
    // cannot access 'value' or other actor-isolated state
    value += 1
  }

  // `nonisolated` is optional here but accepted by the compiler when specified
  // together with `@concurrent`.
  @concurrent
  nonisolated func canRunAnywhere() async {
    // cannot access 'value' or other actor-isolated state
  }
}

// error: global function 'runsOnMainActor()' has multiple actor-isolation attributes (@MainActor and @concurrent)
@MainActor @concurrent func runsOnMainActor() async {}

// error: cannot use @concurrent on global function 'runsSomewhere(isolation:)' because it has an isolated parameter: 'isolation'
@concurrent func runsSomewhere(isolation: isolated (any Actor)?) async {}

// error: cannot use '@concurrent' together with '@isolated(any)'
func longCompute(fn: @concurrent @isolated(any) () async -> Void) async {}
```

```swift
// From src-14 §`@concurrent` functions — Sendable checking on argument and result
class NotSendable {}

@concurrent
func alwaysSwitch(ns: NotSendable) async { ... }

actor MyActor {
  let ns: NotSendable = .init()

  func callConcurrent() async {
    await alwaysSwitch(ns: ns) // error

    let disconnected = NotSendable()
    await alwaysSwitch(ns: disconnected) // okay
  }
}
```

```swift
// From src-14 §Task isolation inheritance
class NotSendable {
  var value = 0
}

nonisolated(nonsending)
func createTask(ns: NotSendable) async {
  Task {
    // This task does not run on the same actor as `createTask`

    ns.value += 1 // error
  }
}
```

```swift
// From src-14 §`#isolation` macro expansion — nonisolated async expands to implicit isolated parameter
nonisolated func printIsolation() async {
  let isolation = #isolation
  print(isolation)
}

@main
struct Program {
  // implicitly isolated to @MainActor
  static func main() async throws {
    await printIsolation()
  }
}
```

```swift
// From src-14 §`#isolation` macro expansion — synchronous nonisolated #isolation is nil
func printIsolation() {
  let isolation = #isolation
  print(isolation)
}

@main
struct Program {
  // implicitly isolated to @MainActor
  static func main() async throws {
    printIsolation()
  }
}
```

```swift
// From src-14 §Isolation inference for closures
class NotSendable { ... }

@MainActor
func closureOnMain(ns: NotSendable) async {
  let syncClosure: () -> Void = {
    // inferred to be @MainActor-isolated
    print(ns)
  }

  syncClosure()

  let asyncClosure: (NotSendable) async -> Void = {
    // inferred to be @MainActor-isolated
    print($0)
  }

  await asyncClosure(ns)
}
```

```swift
// From src-14 §Function conversions — invalid result type
class NotSendable {}
actor MyActor {
  var ns = NotSendable()

  func getState() -> NotSendable { ns }
}

func invalidResult(a: MyActor) async -> NotSendable {
  let grabActorState: nonisolated(nonsending) () async -> NotSendable = a.getState // error

  return await grabActorState()
}
```

```swift
// From src-14 §Function conversions — nonisolated(nonsending) to actor-isolated is allowed
class NotSendable {}

nonisolated(nonsending)
func performAsync(_ ns: NotSendable) async { ... }

@MainActor
func convert(ns: NotSendable) async {
  // Okay because 'performAsync' will run on the main actor
  let runOnMain: @MainActor (NotSendable) async -> Void = performAsync

  await runOnMain(ns)
}
```

```swift
// From src-14 §Non-`@Sendable` function conversions
class NotSendable {
  var value = 0
}

nonisolated(nonsending)
func convert(closure: () -> Void) async {
  let ns = NotSendable()
  let disconnectedClosure = {
    ns.value += 1
  }
  let valid: @MainActor () -> Void = disconnectedClosure // okay
  await valid()

  let invalid: @MainActor () -> Void = closure // error
  await invalid()
}
```

```swift
// From src-14 §Non-`@Sendable` function conversions — @concurrent → @MainActor invalid
nonisolated(nonsending)
func convert(
    fn1: @escaping @concurrent () async -> Void,
) async {
    let fn2: @MainActor () async -> Void = fn1 // error

    await withDiscardingTaskGroup { group in
      group.addTask { await fn2() }
      group.addTask { await fn2() }
    }
}
```

```swift
// From src-14 §Region isolation rules
class NotSendable {}

nonisolated(nonsending)
func identity<T>(_ t: T) async -> T {
  return t
}

actor MyActor {
  func isolatedToSelf() async -> sending NotSendable {
    let ns = NotSendable()
    return await identity(ns)
  }
}
```

```swift
// From src-14 §Executor switching
@MainActor func runOnMainExecutor() async {
  // switch to main actor executor

  await runOnGenericExecutor()

  // switch to main actor executor
}

@concurrent func runOnGenericExecutor() async {
  // switch to generic executor

  await Task { @MainActor in
    // switch to main actor executor
    ...
  }.value

  // switch to generic executor
}
```

```swift
// From src-14 §Executor switching — nonisolated function inherits caller's executor
@MainActor func runOnMainExecutor() async { ... }

class NotSendable { var value = 0 }

actor MyActor {
  let ns: NotSendable = .init()

  func callNonisolatedFunction() async {
    await inheritIsolation(ns)
  }
}

nonisolated func inheritIsolation(_ ns: NotSendable) async {
  // switch to isolated parameter's executor

  await runOnMainExecutor()

  // switch to isolated parameter's executor

  ns.value += 1
}
```

```swift
// From src-14 §ABI compatibility — two-entry-point ABI shim pattern
@_alwaysEmitIntoClient
public func myAsyncFunc() async {
  // original implementation
}

@concurrent
@_silgen_name(...) // to preserve the original symbol name
@usableFromInline
internal func abi_myAsyncFunc() async {
  // existing compiled code will continue to always run calls to this function
  // on the generic executor.
  await myAsyncFunc()
}
```

## Caveats and pitfalls

- "Marking a class `@unchecked Sendable` is unsafe and should be avoided" — n/a (not present in this source); see warning below instead.
- "It's confusing that the two calls to methods on `NotSendable` have different isolation behavior, because both methods are `nonisolated`."
  (SRC: src-14 §Motivation)
- "It's common for library authors to mistakenly vend an API like this, because the data-race safety error only manifests when calling the API from an actor."
  (SRC: src-14 §Motivation)
- "This sendable checking is often a source of false positives that make higher-order async APIs extremely difficult to write."
  (SRC: src-14 §Motivation)
- "the default isolation rules are too complicated."
  (SRC: src-14 §Motivation)
- "`@concurrent` cannot be applied to synchronous functions. This is an artificial limitation that could later be lifted if use cases arise."
  (SRC: src-14 §`@concurrent` functions)
- Capturing a non-Sendable value in an unstructured `Task {}` inside a `nonisolated(nonsending)` function is an error because the value can be used concurrently between the caller and the new task (SRC: src-14 §Task isolation inheritance).
- "this introduces a semantic difference compared to synchronous nonisolated functions, where there is no implicit isolated parameter and `#isolation` always expands to `nil`."
  (SRC: src-14 §`#isolation` macro expansion)
- "if the nonisolated async function was called from an actor with a custom executor, the task executor preference will not apply. Otherwise, the code will risk a data-race"
  (SRC: src-14 §Executor switching)
- "adding `nonisolated(nonsending)` to a function that is actor-isolated, or changing a function from `@concurrent` to `nonisolated(nonsending)`, is not a resilient change."
  (SRC: src-14 §Implications on adoption)
- "Many programmers have internalized the SE-0338 semantics, and making this change several years after SE-0338 was accepted creates an unfortunate intermediate state where it's difficult to understand the semantics of a nonisolated async function without understanding the build settings of the module you're writing code in."
  (SRC: src-14 §Source compatibility)

## Related claims worth verifying

- Reference to SE-0338 ("Clarify the Execution of Non-Actor-Isolated Async Functions") as the previous proposal that established the current default behavior (SRC: src-14 §Motivation). Likely needs another source for SE-0338 details.
- Reference to SE-0421 as an example of the concurrency library transitioning APIs to inheriting caller isolation via isolated parameters (SRC: src-14 §Motivation). Likely needs another source for SE-0421 details.
- Reference to SE-0297 import-as-async heuristic for Objective-C interop (SRC: src-14 §Import-as-async heuristic). Likely needs another source for SE-0297 details.
- Reference to the vision document "Improving the approachability of data-race safety" (SRC: src-14 §Header). Likely needs another source.
- Reference to migration/adoption tooling for upcoming features (SRC: src-14 §Source compatibility). Likely needs another source.
