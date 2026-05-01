---
id: src-60
url: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0306-actors.md
title: "SE-0306: Actors"
author: null
accessed: 2026-05-01
type: paper
status: complete
transcript_url: null
---

## Key concepts

> "An actor is a reference type that protects access to its mutable state, and is introduced with the keyword `actor`"
> (SRC: src-60 §Proposed solution > Actors)

> "Actor isolation is how actors protect their mutable state. For actors, the primary mechanism for this protection is by only allowing their stored instance properties to be accessed directly on `self`."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "balance is *actor-isolated*, meaning that it can only be accessed directly from within the specific actor it is tied to or 'isolated by'."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "All declarations on an instance of an actor, including stored and computed instance properties (like `balance`), instance methods (like `transfer(amount:to:)`), and instance subscripts, are all actor-isolated by default."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "Any declaration that is not actor-isolated is *non-isolated* and cannot synchronously access any actor-isolated declaration."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "A reference to an actor-isolated declaration from outside that actor is called a *cross-actor reference*."
> (SRC: src-60 §Proposed solution > Actor isolation)

> "Actor-isolated functions are [reentrant](https://en.wikipedia.org/wiki/Reentrancy_(computing)). When an actor-isolated function suspends, reentrancy allows other work to execute on the actor before the original actor-isolated function resumes, which we refer to as *interleaving*."
> (SRC: src-60 §Proposed solution > Actor reentrancy)

> "Reentrancy means that execution of asynchronous actor-isolated functions may 'interleave' at suspension points, leading to increased complexity in programming with such actors, as every suspension point must be carefully inspected if the code *after* it depends on some invariants that could have changed before it suspended."
> (SRC: src-60 §"Interleaving" execution with reentrant actors)

> "Interleaving executions still respect the actor's 'single-threaded illusion', i.e., no two functions will ever execute *concurrently* on any given actor. However they may *interleave* at suspension points."
> (SRC: src-60 §"Interleaving" execution with reentrant actors)

> "All actor types implicitly conform to a new protocol, `Actor`: `protocol Actor : AnyObject, Sendable { }`"
> (SRC: src-60 §Proposed solution > Protocol conformances)

- The Swift concurrency model intends to provide a safe programming model that statically detects data races and other common concurrency bugs (SRC: src-60 §Introduction).
- Each actor protects its own data through *data isolation*, ensuring that only a single thread will access that data at a given time, even when many clients are concurrently making requests of the actor (SRC: src-60 §Introduction).
- Actors are reference types like classes but do not support inheritance, and therefore do not have features such as `required` and `convenience` initializers, overriding, `class` members, `open` and `final` (SRC: src-60 §Detailed design > Actors).
- By default, the instance methods, properties, and subscripts of an actor have an isolated `self` parameter; this is true even for methods added retroactively on an actor via an extension (SRC: src-60 §Detailed design > Actors).
- Static methods, properties, and subscripts do not have a `self` parameter that is an instance of the actor, so they are not actor-isolated (SRC: src-60 §Detailed design > Actors).
- A function (including accessors) is actor-isolated if it is defined on an actor type (including protocols where `Self` conforms to `Actor`, and extensions thereof) (SRC: src-60 §Actor isolation checking).
- A mutable instance property or instance subscript is actor-isolated if it is defined on an actor type (SRC: src-60 §Actor isolation checking).
- Note: SE-0306 (this document) does not introduce `MainActor` or global actors. The proposal's Revision history records: "Removed global actors; they will be part of a separate document" (in second pitch changes) (SRC: src-60 §Revision history). Likewise, `nonisolated` was removed from this proposal and deferred to SE-0313 on controlling actor isolation (SRC: src-60 §Revision history).

## Behaviors and patterns

- Actor-isolated declarations can freely refer to other actor-isolated declarations on the same actor instance (on `self`) (SRC: src-60 §Proposed solution > Actor isolation).
- Cross-actor references are permissible in two ways: (1) cross-actor reference to immutable state from anywhere in the same module as the actor is defined, because once initialized that state can never be modified; (2) reference performed with an asynchronous function invocation (SRC: src-60 §Proposed solution > Actor isolation).
- Asynchronous function invocations are turned into "messages" requesting that the actor execute the corresponding task; messages are stored in the actor's "mailbox", and the caller may be suspended until the actor processes the message (SRC: src-60 §Proposed solution > Actor isolation).
- An actor processes the messages in its mailbox one-at-a-time, so a given actor will never have two concurrently-executing tasks running actor-isolated code (SRC: src-60 §Proposed solution > Actor isolation).
- At the implementation level, each actor instance contains its own serial executor; the default serial executor runs partial tasks one-at-a-time. Unlike a serial DispatchQueue, tasks awaiting an actor are NOT guaranteed to be run in the same order they originally awaited that actor; the runtime considers task priority to avoid priority inversions (SRC: src-60 §Proposed solution > Actor isolation, Implementation note).
- Cross-actor references to an actor property are permitted as an asynchronous call so long as they are read-only accesses; cross-actor property mutations are not permitted (SRC: src-60 §Proposed solution > Actor isolation).
- Cross-actor `inout` operations cannot be reasonably supported because there would be an implicit suspension point between the "get" and the "set" (SRC: src-60 §Proposed solution > Actor isolation).
- From outside a module, immutable `let`s must be referenced asynchronously; this preserves the ability for the defining module to evolve a `let` into a `var` without breaking clients (SRC: src-60 §Proposed solution > Actor isolation).
- Synchronous actor functions can be called synchronously on the actor's `self`, but cross-actor references to such methods require an asynchronous call (SRC: src-60 §Proposed solution > Actor isolation).
- Every actor type implicitly conforms to the `Sendable` protocol because actors protect their mutable state and can therefore be freely shared across concurrently-executing code (SRC: src-60 §Cross-actor references and Sendable types).
- All cross-actor references can only involve types that conform to `Sendable`. For a cross-actor asynchronous call, the argument and result types must conform to `Sendable`. For a cross-actor reference to an immutable property, the property type must conform to `Sendable` (SRC: src-60 §Cross-actor references and Sendable types).
- A `@Sendable` closure is always non-isolated; therefore actor-isolated declarations must be accessed asynchronously from within a `@Sendable` closure (SRC: src-60 §Closures).
- A closure that is not `@Sendable` cannot escape the concurrency domain in which it was formed; if formed within an actor-isolated context, it will be actor-isolated (SRC: src-60 §Closures).
- A closure formed within an actor-isolated context is actor-isolated if it is non-`@Sendable`, and non-isolated if it is `@Sendable` (SRC: src-60 §Closures).
- The closure passed to `Task.detached` is non-isolated because that function requires a `@Sendable` function; the closure passed to `forEach` is actor-isolated to `self` because it takes a non-`@Sendable` function (SRC: src-60 §Closures).
- An actor-isolated non-`async` declaration can only be synchronously accessed from another declaration that is isolated to the same actor (SRC: src-60 §References and actor isolation).
- An actor-isolated declaration can be asynchronously accessed from any declaration; such accesses must be annotated with `await`, and semantically the program switches to the actor to perform the operation, then switches back to the caller's executor afterward (SRC: src-60 §References and actor isolation).
- Reentrancy eliminates a source of deadlocks where two actors depend on each other, can improve overall performance by not unnecessarily blocking work, and offers opportunities for better scheduling of higher-priority tasks (SRC: src-60 §Proposed solution > Actor reentrancy).
- Because state can change across an `await` when an interleaved task mutates it, developers must be sure not to break invariants across an `await` (SRC: src-60 §Proposed solution > Actor reentrancy).
- The easiest way to avoid breaking invariants across an `await` is to encapsulate state updates in synchronous actor functions; synchronous code in an actor provides a critical section, whereas an `await` interrupts a critical section (SRC: src-60 §"Interleaving" execution with reentrant actors).
- This proposal provides only reentrant actors; opt-in non-reentrancy is described as a future direction (SRC: src-60 §Reentrancy Summary).
- A protocol requirement can be satisfied by a witness if the requirement is `async`, or the requirement and witness are both actor-isolated (SRC: src-60 §Protocol conformance).
- An actor can satisfy an asynchronous protocol requirement with a synchronous one, in which case the normal notion of asynchronously accessing a synchronous declaration on an actor applies (SRC: src-60 §Protocol conformance).
- The `Actor` protocol can be used to write generic operations that work across all actors; instance properties, functions, and subscripts defined on the `Actor` protocol (including extensions) are actor-isolated to the `self` actor (SRC: src-60 §Proposed solution > Protocol conformances).
- No other kind of concrete type (class, enum, struct, etc.) can conform to the `Actor` protocol because they cannot define actor-isolated operations (SRC: src-60 §Proposed solution > Protocol conformances).
- Partial applications of isolated functions are only permitted when the expression is a direct argument whose corresponding parameter is non-Sendable (SRC: src-60 §Partial applications).
- A key path cannot involve a reference to an actor-isolated declaration (SRC: src-60 §Key paths).
- Actor-isolated stored properties can be passed into synchronous functions via `inout` parameters, but it is ill-formed to pass them to asynchronous functions via `inout` parameters (SRC: src-60 §inout parameters).
- An actor type can be declared `@objc`, which implicitly provides conformance to `NSObjectProtocol`. A member of an actor can only be `@objc` if it is either `async` or is not isolated to the actor (SRC: src-60 §Actor interoperability with Objective-C).
- Within the same module, synchronous access to `let` properties on an actor instance is allowed; outside the module, access must be asynchronous (SRC: src-60 §Cross-actor lets).

## Code examples

```swift
// From src-60 §Proposed solution > Actors
actor BankAccount {
  let accountNumber: Int
  var balance: Double

  init(accountNumber: Int, initialDeposit: Double) {
    self.accountNumber = accountNumber
    self.balance = initialDeposit
  }
}
```

```swift
// From src-60 §Proposed solution > Actor isolation
extension BankAccount {
  enum BankError: Error {
    case insufficientFunds
  }

  func transfer(amount: Double, to other: BankAccount) throws {
    if amount > balance {
      throw BankError.insufficientFunds
    }

    print("Transferring \(amount) from \(accountNumber) to \(other.accountNumber)")

    balance = balance - amount
    other.balance = other.balance + amount  // error: actor-isolated property 'balance' can only be referenced on 'self'
  }
}
```

```swift
// From src-60 §Proposed solution > Actor isolation (correct async transfer)
extension BankAccount {
  func transfer(amount: Double, to other: BankAccount) async throws {
    assert(amount > 0)

    if amount > balance {
      throw BankError.insufficientFunds
    }

    print("Transferring \(amount) from \(accountNumber) to \(other.accountNumber)")

    // Safe: this operation is the only one that has access to the actor's isolated
    // state right now, and there have not been any suspension points between
    // the place where we checked for sufficient funds and here.
    balance = balance - amount

    // Safe: the deposit operation is placed in the `other` actor's mailbox; when
    // that actor retrieves the operation from its mailbox to execute it, the
    // other account's balance will get updated.
    await other.deposit(amount: amount)
  }
}
```

```swift
// From src-60 §Proposed solution > Actor isolation (cross-actor property access)
func checkBalance(account: BankAccount) async {
  print(await account.balance)   // okay
  await account.balance = 1000.0 // error: cross-actor property mutations are not permitted
}
```

```swift
// From src-60 §Closures
extension BankAccount {
  func endOfMonth(month: Int, year: Int) {
    // Schedule a task to prepare an end-of-month report.
    Task.detached {
      let transactions = await self.transactions(month: month, year: year)
      let report = Report(accountNumber: self.accountNumber, transactions: transactions)
      await report.email(to: self.accountOwnerEmailAddress)
    }
  }
}
```

```swift
// From src-60 §Actor reentrancy (interleaving hazard)
actor DecisionMaker {
  let friend: Friend

  // actor-isolated opinion
  var opinion: Decision = .noIdea

  func thinkOfGoodIdea() async -> Decision {
    opinion = .goodIdea                       // <1>
    await friend.tell(opinion, heldBy: self)  // <2>
    return opinion // 🤨                      // <3>
  }

  func thinkOfBadIdea() async -> Decision {
    opinion = .badIdea                       // <4>
    await friend.tell(opinion, heldBy: self) // <5>
    return opinion // 🤨                     // <6>
  }
}
```

```swift
// From src-60 §References and actor isolation
actor MyActor {
  let name: String
  var counter: Int = 0
  func f()
}

extension MyActor {
  func g(other: MyActor) async {
    print(name)          // okay, name is non-isolated
    print(other.name)    // okay, name is non-isolated
    print(counter)       // okay, g() is isolated to MyActor
    print(other.counter) // error: g() is isolated to "self", not "other"
    f()                  // okay, g() is isolated to MyActor
    await other.f()      // okay, other is not isolated to "self" but asynchronous access is permitted
  }
}
```

```swift
// From src-60 §Proposed solution > Protocol conformances
protocol Actor : AnyObject, Sendable { }
```

```swift
// From src-60 §Actor interoperability with Objective-C
@objc actor MyActor {
    @objc func synchronous() { } // error: part of actor's isolation domain
    @objc func asynchronous() async { } // okay: asynchronous, exposed to Objective-C as a method that accepts a completion handler
    @objc nonisolated func notIsolated() { } // okay: non-isolated
}
```

## Caveats and pitfalls

- "cross-actor `inout` operations cannot be reasonably supported because there would be an implicit suspension point between the 'get' and the 'set' that could introduce what would effectively be race conditions"
  (SRC: src-60 §Proposed solution > Actor isolation, Rationale).
- "setting properties asynchronously may make it easier to break invariants unintentionally if, e.g., two properties need to be updated at once to maintain an invariant"
  (SRC: src-60 §Proposed solution > Actor isolation, Rationale).
- "Since the actor is reentrant this code is wrong and will return an arbitrary opinion if the actor begins to think of a few ideas at the same time."
  (SRC: src-60 §"Interleaving" execution with reentrant actors).
- "The potential for interleaved execution at suspension points is the primary reason for the requirement that every suspension point be marked by `await` in the source code... It is an indicator that any shared state might change across the `await`, so one should avoid breaking invariants across an `await`, or otherwise depending on the state 'before' to be identical to the state 'after'."
  (SRC: src-60 §"Interleaving" execution with reentrant actors).
- "non-entrancy can result in deadlock if a task involves calling back into the actor"
  (SRC: src-60 §Deadlocks with non-reentrant actors).
- "if it is non-reentrant, it will completely serialize the download of images: once a single client asked for an image, all other clients are blocked from starting any requests--even ones that would hit the cache or which ask for images at different URLs---until that first client has had its image fully downloaded and decoded."
  (SRC: src-60 §Unnecessary blocking with non-reentrant actors).
- "Allowing the formation of a key path that references an actor-isolated property or subscript would permit accesses to the actor's protected state from outside of the actor isolation domain."
  (SRC: src-60 §Key paths, Rationale).
- "this restriction prevents exclusivity violations where the modification of the actor-isolated `balance` is initiated by passing it as `inout` to a call that is then suspended, and another task executed on the same actor then attempts to access `balance`. Such an access would then result in an exclusivity violation that will terminate the program."
  (SRC: src-60 §inout parameters, Rationale).
- "Nearly all changes in actor isolation are breaking changes... A class cannot be turned into an actor or vice versa. The actor isolation of a public declaration cannot be changed."
  (SRC: src-60 §Effect on API resilience).

## Related claims worth verifying

- `MainActor` and global actors: not defined in this proposal — the Revision history says "Removed global actors; they will be part of a separate document" (SRC: src-60 §Revision history). Needs another source (e.g., SE-0316 Global actors).
- `nonisolated` keyword: removed from this proposal and deferred to a follow-up on controlling actor isolation (SE-0313) (SRC: src-60 §Revision history). Likely needs another source for the canonical definition.
- Custom executors: the `Actor` protocol is intentionally left blank pending the custom executors proposal which will introduce requirements (SRC: src-60 §Proposed solution > Protocol conformances). Likely needs another source.
- Task-chain reentrancy as a possible future spelling like `@reentrant(task)` (SRC: src-60 §Task-chain reentrancy). Future direction; not adopted.
- Non-reentrancy via a `@reentrant` / `@reentrant(never)` attribute is described as a future direction, not part of this proposal (SRC: src-60 §Future Directions > Non-reentrancy).
- Actor inheritance: removed from the proposal; could be reintroduced later (SRC: src-60 §Alternatives considered > Actor inheritance).
