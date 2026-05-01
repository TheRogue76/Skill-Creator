---
id: src-57
url: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0414-region-based-isolation.md
title: "SE-0414: Region-based Isolation"
author: null
accessed: 2026-05-01
type: paper
status: complete
transcript_url: null
---

## Key concepts

> "Swift Concurrency assigns values to *isolation domains* determined by actor and task boundaries. Code running in distinct isolation domains can execute concurrently, and `Sendable` checking defines away concurrent access to shared mutable state by preventing non-`Sendable` values from being passed across isolation boundaries full stop."
> (SRC: src-57 §Introduction)

> "We propose loosening these rules by introducing a new control flow sensitive diagnostic that determines whether a non-`Sendable` value can safely be transferred over an isolation boundary. This is done by introducing the concept of *isolation regions* that allows the compiler to reason conservatively if two values can affect each other."
> (SRC: src-57 §Introduction)

> "An *isolation region* is a set of non-`Sendable` values that can only be aliased or reachable from values that are within the isolation region. An isolation region can be associated with a specific *isolation domain* associated with a task, protected by an actor instance or a global actor, or disconnected from any specific isolation domain."
> (SRC: src-57 §Isolation Regions — Definitions)

> "Formally, two values $x$ and $y$ are defined to be within the same isolation region at a program point $p$ if: 1. $x$ may alias $y$ at $p$. 2. $x$ or a property of $x$ might be referenceable from $y$ via chained access of $y$'s properties at $p$."
> (SRC: src-57 §Proposed solution)

> "Formally, when we pass a non-`Sendable` value $v$ into a function $f$ and the call to $f$ crosses an isolation boundary, then we say that $v$ and $v$'s region are *transferred* into $f$. During the execution of $f$, the only way to reference $v$ or any value in the same region as $v$ is through the parameter bound to $v$ in the implementation of $f$. This deep structural isolation guarantees that values in a region cannot be accessed concurrently."
> (SRC: src-57 §Transferring Values and Isolation Regions)

> "A *disconnected isolation region* is a region that consists only of non-`Sendable` values and is not associated with a specific isolation domain. A value in a disconnected region can be transferred to another isolation domain as long as the value is used uniquely by said isolation domain and never used later outside of that isolation domain lest we introduce races"
> (SRC: src-57 §Disconnected Isolation Regions)

> "An *actor isolated region* is a region that is strongly bound to a specific actor's isolation domain. Since the region is tied to an actor's isolation domain, the values of the region can *never* be transferred into another isolation domain since that would cause the non-`Sendable` value to be used by code both inside and outside the actor's isolation domain allowing for races"
> (SRC: src-57 §Actor Isolated Regions)

> "A task isolated isolation region consists of values that are isolated to a specific task. This can only occur today in the form of the parameters of nonisolated asynchronous functions since unlike actors, tasks do not have non-`Sendable` state that can be isolated to them."
> (SRC: src-57 §Task Isolated Regions)

> "An invalid isolation region is a region that results from conditional control flow causing the merging of regions that can never be merged together due to isolation properties. It is an error to use a value that is in an invalid isolation region since statically the specific region that the value belongs to can not be determined"
> (SRC: src-57 §Invalid Isolation Regions)

- Status: Implemented (Swift 6.0); upcoming feature flag `RegionBasedIsolation` (SRC: src-57 §Header)
- Authors: Michael Gottesman, Joshua Turcotti; review manager Holly Borla (SRC: src-57 §Header)

## Behaviors and patterns

### Motivation

- SE-0302 forbids non-`Sendable` values from being passed across isolation boundaries; the proposal calls this overly conservative because it forbids natural patterns that are already free of data races (SRC: src-57 §Motivation)
- Motivating example: a freshly initialized `Client` passed to `ClientStore.shared.addClient(client)` is rejected as a Sendable violation, even though `client` has no non-Sendable state from its `String`/`Double` parameters, no aliases outside `openNewAccount`, and no further uses (SRC: src-57 §Motivation)
- Programmers are forced to use unsafe escape hatches like `@unchecked Sendable` for patterns that are already race-free (SRC: src-57 §Motivation)

### Proposed solution and isolation regions

- The new control-flow-sensitive diagnostic permits transferring non-`Sendable` values across isolation boundaries, then errors at use-sites of values that have already been transferred (SRC: src-57 §Proposed solution)
- After transfer, any value statically proven not to reference the transferred value can still be used safely; this is proven via *isolation regions* (SRC: src-57 §Proposed solution)
- Two `Client` instances `john` and `joanna` that cannot reference each other belong to different isolation regions and may be used concurrently after transferring one (SRC: src-57 §Proposed solution)
- Assigning `john.friend = joanna` puts both in the same region, so a later use of `joanna` after `addClient(john)` is diagnosed as a potential data race (SRC: src-57 §Proposed solution)
- Programmers do not have to reason about regions at the formal level; the compiler accepts safe transfers and emits diagnostics at potential concurrent access points when it cannot prove safety (SRC: src-57 §Detailed Design — NOTE)

### Notation

- `[(a)]` — single disconnected region with one value (SRC: src-57 §Definitions)
- `[{(a), actorInstance}]` — region isolated to actorInstance (SRC: src-57 §Definitions)
- `[{(x, y), @OtherActor}, (z), (w, t)]` — three regions: `x,y` global-actor isolated, `z` disconnected, `w,t` disconnected together (SRC: src-57 §Definitions)
- `[{(a), Task1}]` — region that is part of Task1's isolation domain (SRC: src-57 §Definitions)

### Region merging rules

- Given `y = f(a_0, ..., a_n)`: (1) all non-Sendable args' regions merge into one; (2) if any `a_i` is non-Sendable and `y` is non-Sendable, `y` joins that merged region; if all args are Sendable, `y` is in a fresh disconnected region; (3) if `y` is mutable: (a) if previously captured by reference, the new region merges with `y`'s old region; (b) otherwise `y`'s old region is forgotten (SRC: src-57 §Rules for Merging Isolation Regions)
- Conservative assumptions: any `a_i` may become reachable from any `a_j` in `f`; `y` may alias an `a_i`; a closure capturing `y` by reference can reach `y`'s new value after assignment (SRC: src-57 §Rules for Merging Isolation Regions)
- `let y = x` or `var y = x` puts `y` in the same region as `x` (rule 2 — copy is like a function returning a copy) (SRC: src-57 §Examples)
- `consume x` does not change region membership of `x`; the no-reuse rules of `consume` still apply (SRC: src-57 §Examples)
- Reassigning a `var y = x` forgets `y`'s prior region by rule 3(b) unless `y` was captured by reference, in which case 3(a) merges old and new regions (SRC: src-57 §Examples)
- Property access `let y = x.f` puts `y` in `x`'s region — all non-Sendable types form one large region containing their non-Sendable state (SRC: src-57 §Examples)
- Property assignment `y.f = x` merges `x` into `y`'s region (SRC: src-57 §Examples)
- A closure capturing `x` and `y` by reference puts `x`, `y`, and the closure in the same region (SRC: src-57 §Examples)
- All function arguments inside the body of a function are considered to be in the same region; for non-Sendable `self`, all method arguments share `self`'s region (SRC: src-57 §Examples)

### Control flow

- After a control-flow statement, the regions of `x` and `y` are merged if any block within the statement merged them — conservative but only over-rejects, never accepts unsafe code (SRC: src-57 §Control Flow)
- The region computation is defined as an optimistic forward dataflow problem (SRC: src-57 §Control Flow; §Isolation Region Dataflow)

### Transferring values across isolation boundaries

- Every non-`Sendable` value belongs to one of: actor-isolated region, task-isolated region, or disconnected (SRC: src-57 §Transferring Values and Isolation Regions)
- When region R1 is merged into actor-isolated region R2 (e.g. by passing into a `@MainActor` func), R1 becomes protected by that domain and can never cross isolation boundaries again (SRC: src-57 §Transferring Values and Isolation Regions)
- Passing `x` to `transferToMainActor(x)` introduces a potential alias to `x` from any `@MainActor` state; `x`'s region merges into `@MainActor` and a later `print(y)` (where `y` was previously aliased to `x`) is an error (SRC: src-57 §Transferring Values and Isolation Regions)
- Default convention for passing non-`Sendable` values across isolation boundaries is a transfer; this does not apply when calling async functions inside the same isolation domain (SRC: src-57 §Transferring Values and Isolation Regions)
- Disconnected regions: transferable to another isolation domain as long as never used outside that domain afterwards (SRC: src-57 §Disconnected Isolation Regions)
- Actor isolated regions for an `actor` contain the actor's non-Sendable fields and any values derived from them (e.g. `self.listHead`, `self.listHead.next`, plus locals derived from them) (SRC: src-57 §Actor Isolated Regions — Actor)
- Actor isolated regions for a global actor contain all global vars isolated to that actor, all instances of nominal types isolated to that actor, and values derived from their fields (SRC: src-57 §Actor Isolated Regions — Global Actor)
- Parameters of an actor method or global-actor isolated function are within the actor's region because callers may pass actor-isolated state; therefore such parameters cannot be transferred (SRC: src-57 §Actor Isolated Regions)
- Disconnecting a value from an actor region in order to transfer it is out of scope of this proposal (SRC: src-57 §Actor Isolated Regions)

### Task isolated regions

- Calling a `nonisolated` async callee from a `nonisolated` async caller is not a transfer because they share the same task's isolation domain (SRC: src-57 §Task Isolated Regions)
- Passing a task-isolated value to `transferToMainActor` is an error because that crosses isolation domains (SRC: src-57 §Task Isolated Regions)

### Merging isolation regions (taxonomy)

- Disconnected + Disconnected → one larger disconnected region (SRC: src-57 §Merging Isolation Regions)
- Disconnected + Actor isolated → expanded actor-isolated region; values in the disconnected region become effectively isolated to that actor and using them in the caller is an error (SRC: src-57 §Merging Isolation Regions)
- Disconnected + Task isolated → expanded task-isolated region; values then cannot be transferred elsewhere (SRC: src-57 §Merging Isolation Regions)
- Actor isolated + Actor isolated → invalid region (only possible via conditional control flow); values become unusable (SRC: src-57 §Merging Isolation Regions)
- Actor isolated + Task isolated → invalid region; the two can run concurrently and neither can be transferred (SRC: src-57 §Merging Isolation Regions)
- Task isolated + Task isolated → impossible: task-isolated regions arise only from function arguments, so two cannot meet (SRC: src-57 §Merging Isolation Regions)

### Weak transfer convention

- Transfer in this proposal is a *weak transfer*: caller may still own the value's memory but cannot access the value through that reference; a strong transfer would require +1 ownership (SRC: src-57 §Weak Transfers)
- Strong transfer would force all async functions to take owned parameters — an ABI break, would prevent readonly/readnone marking, and would harm performance via extra ARC and inlining pressure (SRC: src-57 §Weak Transfers)
- Strong transfer is achievable explicitly via the *transferring* parameter modifier (SRC: src-57 §Weak Transfers)
- Because transfer is weak, a disconnected region transferred into a `nonisolated` async function becomes part of that function's task-isolated domain only for the duration of the call; afterwards the value is disconnected again and may be reused or re-transferred (SRC: src-57 §Weak Transfers)
- Reasons this is safe: a `nonisolated` function has no non-temporary isolated state to escape into, and task-isolated parameters cannot be transferred into a different isolation domain with persistent isolated state (SRC: src-57 §Weak Transfers)

### Non-`Sendable` closures

- A non-`Sendable` closure's region is the merge of its non-`Sendable` captures; a nonisolated closure capturing only disconnected values is itself disconnected and transferable (SRC: src-57 §non-`Sendable` Closures — Captures)
- A closure capturing actor-isolated values is in the actor's region and cannot be transferred (SRC: src-57 §Captures)
- Capturing a non-`Sendable` value into an actor-isolated closure transfers that value into the actor isolation domain; later access in the caller is an error (SRC: src-57 §Captures)
- This rule prevents `assumeIsolated`-style APIs from introducing races by transferring nonisolated function parameters into an isolated closure (SRC: src-57 §Captures)
- Inside the body of a non-`Sendable` closure, the closure and its non-`Sendable` captures are treated as task-isolated, so they cannot be transferred from inside the body (SRC: src-57 §Captures)
- A nonisolated non-`Sendable` synchronous or async closure in a disconnected region can be transferred if not used again locally (SRC: src-57 §Transferring [closures])
- An actor-isolated synchronous non-`Sendable` closure cannot be transferred to a synchronous-closure callsite — transferring would erase the actor identity needed to invoke it on the right executor (SRC: src-57 §Transferring [closures])
- An actor-isolated synchronous non-`Sendable` closure can be transferred to an async-closure parameter because Swift wraps it in an async thunk that hops onto the closure's defining isolation domain (SRC: src-57 §Transferring [closures])
- An actor-isolated async non-`Sendable` closure can always be transferred because invocation always hops to the actor's isolation domain (SRC: src-57 §Transferring [closures])
- If a closure uses any global-actor isolated values, the closure is treated as isolated to that global actor (SRC: src-57 §Closures and Global Actors)

### KeyPath

- A non-`Sendable` keypath that is not actor-isolated is disconnected and transferable as long as not reused locally afterwards (SRC: src-57 §KeyPath)
- A non-`Sendable` keypath isolated to an actor cannot be transferred out (SRC: src-57 §KeyPath)
- If a KeyPath captures values, its region merges those captures; if any capture is actor-isolated the keypath is too (SRC: src-57 §KeyPath)

### Async let

- An async-let initializer that uses a disconnected non-`Sendable` value treats the value as transferred into a `nonisolated` async callee that may further transfer; if only used by sync code and `nonisolated` async functions, it returns to the caller's region after the await (SRC: src-57 §Async Let)
- If the async-let initializer transfers the value into an actor region, it is considered transferred at the point of the async-let declaration and stays transferred even after the await (SRC: src-57 §Async Let)
- Reusing the disconnected value later in the same async-let initializer after transferring is a use-after-transfer error (SRC: src-57 §Async Let)
- A disconnected value can be transferred to only one async-let binding at a time; using it in multiple async-let bindings in one statement is an error (SRC: src-57 §Async Let)
- Actor-region values may not initialize an async-let binding because async-let initializer values are allowed to be transferred further (SRC: src-57 §Async Let)

### Nonisolated actor init/deinit via region isolation

- Region isolation subsumes SE-0327's flow-sensitive diagnostic for nonisolated actor designated initializers and deinitializers; a separate diagnostic is no longer needed (SRC: src-57 §Using transferring to simplify `nonisolated` actor initializers and actor deinitializers)
- `self` enters a nonisolated init/deinit as a strongly-transferred non-`Sendable` value, allowing direct field access; once self escapes (e.g. via `self.callMethod()`), self becomes Sendable and direct stored-property access is no longer permitted (SRC: src-57 §Using transferring to simplify `nonisolated` actor initializers and actor deinitializers)
- In actor deinit, accessing non-`Sendable` fields of self is allowed because actor state is uniquely isolated to that one instance (SRC: src-57 §Using transferring to simplify ... deinitializers)
- In a global-actor-isolated class deinit, non-`Sendable` fields of self cannot be accessed because other instances isolated to the same global actor can share references in the same region (SRC: src-57 §Using transferring to simplify ... deinitializers)

### Async actor initializers with non-Sendable parameters

- Async actor initializers may now accept non-`Sendable` parameters because crossing the isolation boundary into an async init transfers the value into the new actor's region (SRC: src-57 §Using transferring to pass non-Sendable values to async isolated actor initializers)
- Synchronous initializers still require `Sendable` parameters unless the parameter is annotated with the `transferring` modifier (SRC: src-57 §Using transferring to pass non-Sendable values to async isolated actor initializers)

### Struct/tuple field assignment and merging

- Regions are not field-sensitive: assigning to one field of a multi-field struct/tuple merges into the whole aggregate's region rather than overwriting it; otherwise prior region data on other fields would be lost (SRC: src-57 §Regions Merge when assigning to Struct and Tuple type var like bindings)
- Reassigning a multi-field aggregate as a whole (e.g. `box = (y, NonSendable())`) is an assignment, not a merge (SRC: src-57 §Regions Merge ...)
- Single-field structs/tuples can be assigned (instead of merged) since there are no other fields whose region would be lost (SRC: src-57 §Regions Merge ...)

### Accessing `Sendable` fields of non-`Sendable` values after weak transfer

- Classes: only `Sendable` `let` fields are accessible after weak transfer; `var` Sendable fields are unsafe because another concurrency domain may write to them concurrently (SRC: src-57 §Classes)
- Immutable bindings to value types: all `Sendable` subfields are accessible after transfer because copying-by-value to the callee means callee writes don't affect the caller's value (SRC: src-57 §Immutable Bindings to Value Types)
- Mutable bindings to value types: same as immutable, except when the binding is captured by reference in a closure — in that case a mutating capture can race with later access to the field (SRC: src-57 §Mutable Bindings to Value Types)

## Code examples

```swift
// From src-57 §Motivation
// Not Sendable
class Client {
  init(name: String, initialBalance: Double) { ... }
}

actor ClientStore {
  var clients: [Client] = []

  static let shared = ClientStore()

  func addClient(_ c: Client) {
    clients.append(c)
  }
}

func openNewAccount(name: String, initialBalance: Double) async {
  let client = Client(name: name, initialBalance: initialBalance)
  await ClientStore.shared.addClient(client) // Error! 'Client' is non-`Sendable`!
}
```

```swift
// From src-57 §Proposed solution
func openNewAccount(name: String, initialBalance: Double) async {
  let client = Client(name: name, initialBalance: initialBalance)
  await ClientStore.shared.addClient(client)
  client.logToAuditStream() // Error! Already transferred into clientStore's isolation domain... this could race!
}
```

```swift
// From src-57 §Proposed solution
let john = Client(name: "John", initialBalance: 0)
let joanna = Client(name: "Joanna", initialBalance: 0)

john.friend = joanna // (1)

await ClientStore.shared.addClient(john)
await ClientStore.shared.addClient(joanna) // (2) potential data race
```

```swift
// From src-57 §Transferring Values and Isolation Regions
@MainActor func transferToMainActor<T>(_ t: T) async { ... }

func assigningIsolationDomainsToIsolationRegions() async {
  // Regions: []
  let x = NonSendable()
  // Regions: [(x)]
  let y = x
  // Regions: [(x, y)]
  await transferToMainActor(x)
  // Regions: [{(x, y), @MainActor}]
  print(y) // Error!
}
```

```swift
// From src-57 §Disconnected Isolation Regions
@MainActor func transferToMainActor<T>(_ t: T) async { ... }

actor Actor {
  func method() async {
    let x = NonSendable()
    // Regions: [(x)]
    await transferToMainActor(x)
    // Regions: [{(x), @MainActor}]
    print(x) // Error! x being used outside of @MainActor isolated code.
  }
}
```

```swift
// From src-57 §Task Isolated Regions
@MainActor func transferToMainActor(_ x: NonSendable) async { ... }
func nonIsolatedCallee(_ x: NonSendable) async { ... }

func nonIsolatedCaller(_ x: NonSendable) async {
  // Regions: [{(x), Task1}]
  await nonIsolatedCallee(x) // Not a transfer! Same Task!
  await transferToMainActor(x) // Error!
}
```

```swift
// From src-57 §Weak Transfers, `nonisolated` functions, and disconnected isolation regions
actor MyActor {
  var state: NonSendable

  func example() async {
    // Regions: [{(), self}]
    let x = NonSendable()
    // Regions: [(x), {(), self}]
    await nonIsolatedCallee(x)
    // Once it has finished executing, 'x' is disconnected again
    useValue(x) // Ok
    await transferToMainActor(x) // Ok, transferred to @MainActor
    useValue(x) // Error!
  }
}
```

```swift
// From src-57 §Future Directions — Transferring Parameters
actor Actor {
  func method(_ x: transferring NonSendable,
              _ y: NonSendable,
              _ z: NonSendable) async {
    // Regions: [(x), {(y, z), self}]
    await transferToMainActor(x) // Safe: x is transferring
  }
}
```

```swift
// From src-57 §Future Directions — Transferring Parameters
actor Actor {
  func transfer<T>(_ t: transferring T) async {}
  func method() async {
    let a = NonSendable()
    await transfer(a)
    useValue(a) // Error! a was transferred even though same isolation domain.
  }
}
```

```swift
// From src-57 §Future Directions — Transferring Parameters
actor Actor {
  var field: NonSendable
  init(_ x: transferring NonSendable) {
    self.field = x // Safe due to transferring annotation.
  }
}
```

```swift
// From src-57 §Future Directions — Returns Isolated
actor Actor {
  var field: NonSendableType
  func getValue() -> @returnsIsolated NonSendableType {
    let x = NonSendableType()
    if await booleanValue {
      return x // Safe: x is disconnected
    }
    return field // Error! Cannot return value from actor's region.
  }
}
```

## Caveats and pitfalls

- "Region-based isolation opens up a new data-race safety hole when using APIs change the static isolation in the implementation of a `nonisolated` function, such as `assumeIsolated`, because values can become referenced by actor-isolated state without any indication in the function signature"
  (SRC: src-57 §Source compatibility)
- To close the `assumeIsolated` hole, the standard library annotates `assumeIsolated` as requiring its result `T` to conform to `Sendable`; existing uses are staged in as warnings under complete concurrency checking and as errors in Swift 6 mode (SRC: src-57 §Source compatibility)
- Region rules are conservative; without further annotations the compiler must assume any function parameters can become reachable from each other and the result can alias contents of any input (SRC: src-57 §Rules for Merging Isolation Regions)
- Conservative control-flow merging means the analysis may reject programs that are in fact safe, but only over-rejects — never accepts unsafe code (SRC: src-57 §Control Flow)
- Once a disconnected region is merged into an actor-isolated region, every value in that region is permanently considered isolated to that actor (SRC: src-57 §Transferring Values and Isolation Regions)
- Parameters of actor methods and global-actor-isolated functions cannot be transferred because callers might pass actor-isolated state as the argument (SRC: src-57 §Actor Isolated Regions)
- Class non-`Sendable` values: only `let` Sendable fields can be accessed after weak transfer; reading a `Sendable` `var` field can race against a write in the receiving domain (SRC: src-57 §Classes)
- Mutable value-type bindings captured by reference in a closure cannot have their `Sendable` fields read after weak transfer because the closure may write to them (SRC: src-57 §Mutable Bindings to Value Types)
- Region computation is not field-sensitive on multi-field struct/tuple `var` bindings; assigning one field merges rather than overwrites the aggregate's region (SRC: src-57 §Regions Merge when assigning to Struct and Tuple type var like bindings)

## Related claims worth verifying

- The `transferring` parameter modifier (strong transfer convention) is described as a Future Direction in this proposal; full design / final spelling lives in a separate proposal (SRC: src-57 §Future directions — Transferring Parameters). Likely needs another source (SE-0430 `sending`).
- `@returnsIsolated` is explicitly noted as "strawman syntax introduced for the purpose of expositing this extension. It is not an actual proposed or final syntax." (SRC: src-57 §Returns Isolated). Final form requires another source.
- "Disconnected fields and the `disconnect` operator" are proposed as future extensions only (SRC: src-57 §Disconnected Fields and the Disconnect Operator). Likely needs another source for any shipping form.
- "Dynamic isolation domains" are mentioned as a possible extension to allow transferring isolated synchronous closures, but not designed here (SRC: src-57 §Transferring [closures]). Likely needs another source.
- Underlying theory cites the PLDI 2022 paper "A Flexible Type System for Fearless Concurrency" (SRC: src-57 §Acknowledgments). Likely needs another source for full formalism.
- Isolation Region Dataflow is sketched in an appendix as a forward optimistic dataflow over a graph lattice with monotonic transfer (SRC: src-57 §Isolation Region Dataflow). Implementation details likely require the compiler source.
