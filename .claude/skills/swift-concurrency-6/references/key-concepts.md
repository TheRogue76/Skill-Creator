# Key concepts

Definitions of the core Swift concurrency concepts, including Swift 6 strict concurrency and Swift 6.2 approachable concurrency features.

## Table of contents

- [async and await](#async-and-await)
- [Task](#task)
- [Structured concurrency, child tasks, async let, TaskGroup](#structured-concurrency-child-tasks-async-let-taskgroup)
- [Unstructured tasks and detached tasks](#unstructured-tasks-and-detached-tasks)
- [Cancellation](#cancellation)
- [Sendable](#sendable)
- [@Sendable closures](#sendable-closures)
- [@unchecked Sendable](#unchecked-sendable)
- [Region-based isolation and `sending` (SE-0414, SE-0430)](#region-based-isolation-and-sending-se-0414-se-0430)
- [Actor](#actor)
- [Actor isolation and cross-actor references](#actor-isolation-and-cross-actor-references)
- [nonisolated and isolated](#nonisolated-and-isolated)
- [Actor reentrancy](#actor-reentrancy)
- [Main actor and global actors](#main-actor-and-global-actors)
- [Continuations and bridging](#continuations-and-bridging)
- [AsyncSequence and AsyncStream](#asyncsequence-and-asyncstream)
- [Strict concurrency checking (SE-0337)](#strict-concurrency-checking-se-0337)
- [@preconcurrency](#preconcurrency)
- [Swift 6 language mode](#swift-6-language-mode)
- [Swift 6.2 approachable concurrency](#swift-62-approachable-concurrency)
- [Default actor isolation (SE-0466)](#default-actor-isolation-se-0466)
- [nonisolated(nonsending) and @concurrent (SE-0461)](#nonisolatednonsending-and-concurrent-se-0461)
- [Approachable Concurrency build setting](#approachable-concurrency-build-setting)
- [Source disagreements](#source-disagreements)

## async and await

> "An *asynchronous function* or *asynchronous method* is a special kind of function or method that can be suspended while it's partway through execution."

> "Just like 'try' is needed to call functions that are marked 'throws,' 'await' is needed to call functions that are marked 'async.'"

To indicate that a function is asynchronous, write the `async` keyword in its declaration after its parameters; for a function that returns a value, write `async` before the return arrow `->`. For a function that is both asynchronous and throwing, write `async` before `throws`. When calling an asynchronous method, execution suspends until that method returns; you write `await` in front of the call to mark the possible suspension point. The `await` keyword "marks a suspension point that allows an async function to execute". Inside an asynchronous method, the flow of execution can be suspended only when you call another asynchronous method — suspension is never implicit or preemptive — so every possible suspension point is marked with `await`. Marking suspension points with `await` is also called "yielding the thread", because Swift suspends execution on the current thread and runs other code on it. If an expression has multiple async function calls in it, you only need to write `await` once, just like you only need one `try` for an expression with multiple throwing function calls. When dealing with an async expression that throws, put `try` before `await`.

When an async function suspends, it gives control of the thread to the system rather than back to its caller; the system is then free to use the thread for other work. An async function may suspend and resume any number of times, or not at all. An async function may resume onto an entirely different thread than the one it suspended on. "Swift makes no guarantee that the thread which executed the code before the await is the same thread which will pick up the continuation as well". Asynchronous functions can be called only from the body of an asynchronous function/method/property, the static `main()` method of a `@main` type, or an unstructured child task. "There's no safe way to wrap asynchronous code so you can call it from synchronous code and wait for the result. The Swift standard library intentionally omits this unsafe functionality".

## Task

> "A unit of asynchronous work."

> "A task is the basic unit of concurrency in the system. Every asynchronous function is executing in a task. In other words, a _task_ is to _asynchronous functions_, what a _thread_ is to _synchronous functions_."

> "When you create an instance of `Task`, you provide a closure that contains the work for that task to perform. Tasks can start running immediately after creation; you don't explicitly start or schedule them."

`Task` is declared as `struct Task<Success: Sendable, Failure: Error>: Equatable, Hashable, Sendable`. A task can be in one of three states: suspended (schedulable or waiting), running, or completed. Tasks serve three high-level purposes: carrying scheduling info such as priority, serving as a handle for cancellation/queries/manipulation, and carrying user-provided task-local data. It is not a programming error to discard a reference to a task without waiting for it to finish or canceling it; a task runs regardless of whether you keep a reference to it. Discarding the reference gives up the ability to wait for that task's result or cancel it. The `Task` initializer is `@discardableResult` because the task immediately executes and runs to completion even if the handle is unused.

## Structured concurrency, child tasks, async let, TaskGroup

> "Structured concurrency solves this by asking programmers to organize their use of concurrency into high-level tasks and their child component tasks. These tasks become the primary units of concurrency, rather than lower-level concepts like threads."

> "Because of the explicit relationship between tasks and task groups, this approach is called *structured concurrency*."

> "An asynchronous function can create a child task.  Child tasks inherit some of the structure of their parent task, including its priority, but can run concurrently with it.  However, this concurrency is bounded: a function that creates a child task must wait for it to end before returning."

> "A *task group* defines a scope in which one can create new child tasks programmatically. As with all child tasks, the child tasks within the task group scope must complete when the scope exits, and will be implicitly cancelled first if the scope exits with a thrown error."

> "Structured tasks are created using 'async let' and task groups, while unstructured tasks are created using Task and Task.detached."

> "Structured tasks live to the end of the scope where they are declared, like local variables, and are automatically cancelled when they go out of scope, making it clear how long the task will live."

To call an asynchronous function and let it run in parallel, write `async` in front of `let` when defining a constant, then write `await` each time you use the constant. With `async let`, calls start without waiting for the previous one to complete; if there are enough system resources, they can run at the same time. For a fixed amount of concurrency, async-let is scoped like a variable binding and child tasks must complete before the next loop iteration begins. For dynamic numbers of concurrent tasks, the right tool is a task group. Task groups are created using `withTaskGroup` (or `withThrowingTaskGroup` for throwing variants) in any asynchronous context. Once added, child tasks begin executing immediately and in any order. When the group object goes out of scope, completion of all tasks within it will be implicitly awaited. Tasks are arranged in a hierarchy: each task in a task group has the same parent task, and each task can have child tasks. The parent-child hierarchy of tasks forms a tree called the task tree.

Task tree rule: a parent task can only finish its work if all of its child tasks have finished, even in the face of abnormal control-flow. If an awaited child task throws, Swift automatically marks any unawaited sibling tasks as canceled and awaits them before exiting the function. `addTask` always succeeds in adding a child task — even if the group/task has already been cancelled, in which case the new child starts in the cancelled state. `addTaskUnlessCancelled` returns `Bool`: `true` if the task was created, `false` if the group was cancelled and no task was added. `group.next()` returns child task results in completion order (not submission order); returns `nil` when the group is empty. `TaskGroup` and `ThrowingTaskGroup` conform to `AsyncSequence`, enabling `for await result in group`. `withDiscardingTaskGroup` (Swift 5.9) does not hold onto the results of completed child tasks; resources are freed immediately and any thrown error from a child cancels remaining tasks automatically.

## Unstructured tasks and detached tasks

> "Unlike tasks that are part of a task group, an *unstructured task* doesn't have a parent task. You have complete flexibility to manage unstructured tasks in whatever way your program needs, but you're also completely responsible for their correctness."

> "A *detached task* is an unstructured task that is independent of the context in which it is created, meaning that it does not inherit priority, task-local values, or the actor context. A new detached task can be created with the  `Task.detached` function"

Calling the `Task` initializer creates an unstructured task that defaults to running with the same actor isolation, priority, and task-local state as the current task. The `Task` initializer inherits priority, task-local values, and actor isolation from the calling context. Calling `Task.detached(name:priority:operation:)` creates a detached task that defaults to running without any actor isolation and doesn't inherit the current task's priority or task-local state. Unstructured tasks are needed when there is no parent task (e.g. launching from non-async code) or when the task lifetime does not fit a single scope or function. For unstructured tasks, cancellation and errors do not automatically propagate, and the task's result is not implicitly awaited unless explicitly done.

## Cancellation

> "Tasks include a shared mechanism for indicating cancellation, but not a shared implementation for how to handle cancellation."

> "It's the responsibility of the code running as part of the task to check for cancellation whenever stopping is appropriate."

> "task cancellation in Swift is cooperative. Your code must check for cancellation explicitly and wind down execution in whatever way is appropriate."

> "Marking a task as canceled does not stop the task. It simply informs the task that its results are no longer needed."

A task can detect cancellation by calling the `Task.checkCancellation()` type method (which throws `CancellationError` if canceled) or by reading the `Task.isCancelled` type property (which lets you perform clean-up). Cancellation is a purely Boolean state; there is no way to include additional information like the reason for cancellation. Responding to cancellation usually means throwing an error like `CancellationError`, returning `nil` or an empty collection, or returning the partially completed work. Cancelling the parent task results in the cancellation of all child tasks. When a task is canceled, all subtasks that are descendants of that task are automatically canceled too. For work that needs immediate notification of cancellation, use `Task.withTaskCancellationHandler(operation:onCancel:isolation:)`; cancellation remains cooperative. The cancellation handler runs immediately, so any state shared between the handler and the main body is shared mutable state that runs concurrently and must be protected. A task group can be cancelled in three ways: an error thrown out of the `withTaskGroup` body; the task running the group is cancelled; or `cancelAll()` is invoked. In all cases, all tasks become cancelled and any new tasks start out cancelled.

## Sendable

> "A thread-safe type whose values can be shared across arbitrary concurrent contexts without introducing a risk of data races."

> "A type that can be shared from one concurrency domain to another is known as a *sendable* type."

> "Sendable
> - Type: Protocol
> - Usage: A marker protocol that indicates a type can be safely used from any isolation, including none at all
> - Introduced: SE-0302 Sendable and `@Sendable` closures"

`Sendable` values may have no shared mutable state, or may protect that state with a lock or by forcing access to a specific actor. The following can be marked sendable: value types; reference types with no mutable storage; reference types that internally manage access to their state; functions and closures (via `@Sendable`). The `Sendable` protocol has no required methods or properties, but has semantic requirements enforced at compile time. Conformance to `Sendable` must be declared in the same file as the type's declaration.

For an enumeration or structure to satisfy `Sendable`, it must have only sendable members and associated values. Frozen structures and enumerations that meet the requirements implicitly conform to `Sendable`. Structures and enumerations that aren't public and aren't marked `@usableFromInline` implicitly conform to `Sendable` when they meet the requirements. All actor types implicitly conform to `Sendable` because actors ensure all access to their mutable state is performed sequentially. For a class to satisfy `Sendable` it must: be marked `final`; contain only stored properties that are immutable and sendable; have no superclass or have `NSObject` as the superclass. Classes marked `@MainActor` are implicitly sendable because the main actor coordinates all access to its state; such classes can have stored properties that are mutable and nonsendable. "Many value types consist entirely of `Sendable` properties. The compiler will treat types like this as implicitly `Sendable`, but _only_ when they are non-public". "A `Sendable` conformance is part of a type's public API contract, which is up to you to declare".

## @Sendable closures

> "@Sendable
> - Type: Attribute
> - Usage: Functions cannot conform to protocols, so an attribute is required to express the same concept
> - Introduced: SE-0302 Sendable and `@Sendable` closures"

Sendable functions and closures are marked with the `@Sendable` attribute rather than conforming to the protocol. Any values captured by a sendable function or closure must be sendable. Sendable closures must use only by-value captures, and the captured values must be of a sendable type. In a context that expects a sendable closure, a closure that meets the requirements implicitly conforms to `Sendable` — for example, in a call to `Task.detached(priority:operation:)`. The closure passed to `Task { ... }` is inferred to be a Sendable closure; this can be written explicitly with `@Sendable`. A Sendable closure cannot capture a mutable local variable; anything captured must be Sendable; a synchronous Sendable closure cannot be actor-isolated. A `@Sendable` closure is always non-isolated; therefore actor-isolated declarations must be accessed asynchronously from within a `@Sendable` closure.

## @unchecked Sendable

`@unchecked Sendable` declares conformance without compiler enforcement; the programmer is responsible for correctness (e.g., guarding state with a lock or queue). "You are responsible for the correctness of unchecked sendable types, for example, by protecting all access to its state with a lock or a queue". `@unchecked Sendable` also disables the rule that conformance must be in the same file as the type's declaration. A reference type that does its own internal synchronization (e.g., uses a lock consistently) is conceptually Sendable but the compiler cannot reason about it; use `@unchecked Sendable` to disable the compiler's checking. "Be careful with this, because smuggling mutable state through @unchecked Sendable undermines the data race safety guarantees Swift is providing". A type already doing manual synchronization can be marked `@unchecked Sendable` to express this to the compiler.

## Region-based isolation and `sending` (SE-0414, SE-0430)

> "Region-Based Isolation
> - Type: concept
> - Usage: Allows the compiler to relax `Sendable` checking in specific circumstances
> - Introduced: SE-0414 Region-based Isolation"

> "An *isolation region* is a set of non-`Sendable` values that can only be aliased or reachable from values that are within the isolation region. An isolation region can be associated with a specific *isolation domain* associated with a task, protected by an actor instance or a global actor, or disconnected from any specific isolation domain."

> "We propose loosening these rules by introducing a new control flow sensitive diagnostic that determines whether a non-`Sendable` value can safely be transferred over an isolation boundary. This is done by introducing the concept of *isolation regions* that allows the compiler to reason conservatively if two values can affect each other."

SE-0414 ships in Swift 6.0 with upcoming feature flag `RegionBasedIsolation`. The new control-flow-sensitive diagnostic permits transferring non-`Sendable` values across isolation boundaries, then errors at use-sites of values that have already been transferred. After transfer, any value statically proven not to reference the transferred value can still be used safely; this is proven via isolation regions. Every non-`Sendable` value belongs to one of: actor-isolated region, task-isolated region, or disconnected. A *disconnected isolation region* is a region that consists only of non-`Sendable` values and is not associated with a specific isolation domain; a value in a disconnected region can be transferred to another isolation domain as long as the value is used uniquely by said isolation domain. Region rules are conservative; conservative control-flow merging may reject programs that are in fact safe, but only over-rejects — never accepts unsafe code. "Region-Based Isolation can really only work within the scope of a single function body".

> "sending
> - Type: Keyword
> - Usage: Express the concurrent usage of parameters and return values into the type system
> - Introduced: SE-0430 `sending` parameter and result values"

The compiler will permit non-`Sendable` values to cross an isolation boundary if it can prove it can be done safely; functions that explicitly state they require this (via `sending`) can use the values within their implementations with less restrictions.

## Actor

> "An actor is a reference type that protects access to its mutable state, and is introduced with the keyword `actor`"

> "actor
> - Type: Keyword
> - Usage: Defines a new reference type that protects mutable state
> - Introduced: SE-0306 Actors"

> "Actors are a synchronization mechanism for shared mutable state."

Actors are a new kind of type in Swift; they can have properties, methods, initializers, subscripts, conform to protocols, and be augmented with extensions. Like classes they are reference types because the purpose of actors is to express shared mutable state. Unlike classes, actors do not support inheritance, and therefore do not have features such as `required`/`convenience` initializers, overriding, `class` members, or `open`/`final`. Introduce an actor with the `actor` keyword followed by its definition in braces; instances are created with the same initializer syntax as structures and classes. Every actor type implicitly conforms to the `Sendable` protocol. All actor types implicitly conform to a new protocol, `Actor`: `protocol Actor : AnyObject, Sendable { }`.

## Actor isolation and cross-actor references

> "Actor isolation is how actors protect their mutable state. For actors, the primary mechanism for this protection is by only allowing their stored instance properties to be accessed directly on `self`."

> "All declarations on an instance of an actor, including stored and computed instance properties (like `balance`), instance methods (like `transfer(amount:to:)`), and instance subscripts, are all actor-isolated by default."

> "A reference to an actor-isolated declaration from outside that actor is called a *cross-actor reference*."

> "Whenever you read or modify a piece of data, Swift ensures that no other code is modifying it concurrently. This guarantee is called *data isolation*."

When you access a property or method of an actor from outside, you use `await` to mark the potential suspension point. Code that's part of the actor doesn't write `await` when accessing the actor's properties. Code outside the actor that tries to access an actor's properties directly (without `await`) produces a compile-time error. Cross-actor references to an actor property are permitted as an asynchronous call so long as they are read-only accesses; cross-actor property mutations are not permitted. Cross-actor `inout` operations cannot be reasonably supported because there would be an implicit suspension point between the "get" and the "set". All cross-actor references can only involve types that conform to `Sendable`. At the implementation level, each actor instance contains its own serial executor; the default serial executor runs partial tasks one-at-a-time. Unlike a serial DispatchQueue, tasks awaiting an actor are not guaranteed to be run in the same order they originally awaited that actor; the runtime considers task priority to avoid priority inversions.

## nonisolated and isolated

> "nonisolated
> - Type: keyword
> - Usage: Explicitly turn off actor isolation for a declaration
> - Introduced: SE-0313 Improved control over actor isolation"

> "Nonisolated means that this method is treated as being outside the actor, even though it is, syntactically, described on the actor."

> "Something that does not require the protection of an actor is `nonisolated`."

> "isolated
> - Type: keyword
> - Usage: Defines static isolation via a parameter of a function
> - Introduced: SE-0313 Improved control over actor isolation"

`nonisolated` methods cannot reference mutable state on the actor; they can reference immutable state (e.g. an ID number), but accessing mutable state produces an error. `nonisolated` does not turn off compiler protection; the compiler still prevents mistakes. The compiler will check that the `nonisolated` claim is true — accessing actor state from a nonisolated function is a compile error. SE-0449 (Swift 6.1) makes `nonisolated` usable on any declaration including extensions and inheritance clauses. `nonisolated` on a type is a feature introduced in Swift 6.1; when applied, all of the type's properties and methods are automatically nonisolated.

## Actor reentrancy

> "Actor-isolated functions are reentrant. When an actor-isolated function suspends, reentrancy allows other work to execute on the actor before the original actor-isolated function resumes, which we refer to as *interleaving*."

> "Interleaving executions still respect the actor's 'single-threaded illusion', i.e., no two functions will ever execute *concurrently* on any given actor. However they may *interleave* at suspension points."

> "Actor reentrancy prevents deadlocks and guarantees forward progress, but it requires you to check your assumptions across each await."

> "This is what actor reentrancy means; new work items on an actor can make progress while one or more older work items on it are suspended."

Carrying assumptions about state across an `await` can lead to bugs even without low-level data races (e.g. cache being repopulated by another concurrent task during a download). The easiest way to avoid breaking invariants across an `await` is to encapsulate state updates in synchronous actor functions; synchronous code in an actor provides a critical section. Actor items can complete in non-FIFO order. The runtime may move higher-priority items ahead of lower-priority ones in an actor, addressing priority inversion. Actors execute the highest-priority work first; this eliminates priority inversions and is a significant difference from serial Dispatch queues, which execute strictly FIFO. "Actors are not queues".

## Main actor and global actors

> "The main actor is a global singleton instance of the MainActor type."

> "An actor is an object that protects access to mutable data by forcing code to take turns accessing that data."

> "@MainActor
> - Type: annotation
> - Usage: The global actor annotation for the `MainActor` type
> - Introduced: SE-0316 Global actors"

In an app, the main actor protects all of the data used to show the UI; it takes turns rendering the UI, handling UI events, and running code that queries or updates the UI. The main actor is closely related to but not the same as the main thread; the main actor has private mutable state, and the main thread serializes access to that state — when you run code on the main actor, Swift executes it on the main thread. To ensure a function always runs on the main actor, mark it with the `@MainActor` attribute; from main-actor code you can call it synchronously, but from non-main-actor code you must `await` it. You can write `@MainActor` on a structure, class, or enumeration to ensure all methods and property access run on the main actor. The main actor differs from a normal actor in two important ways: it performs all of its synchronization through the main dispatch queue, and code/data that needs to be on the main thread is scattered across SwiftUI/AppKit/UIKit, system frameworks, and UI-facing parts of data models. From a runtime perspective, the main actor is interchangeable with using `DispatchQueue.main`. The main actor abstracts the main thread, which is disjoint from the cooperative pool, so calls to/from the main actor require a context switch.

A normal actor can have multiple instances each providing independent isolation; `MainActor` is a singleton, so the type alone identifies the actor and main-actor isolation can be marked using just an attribute. You can define your own singleton global actors using the `@globalActor` attribute.

## Continuations and bridging

> "Continuations
> - Type: Type
> - Usage: Makes it possible to wrap up callback-based code so it can be used with `await`
> - Introduced: SE-0300 Continuations for interfacing async tasks with synchronous code"

> "Continuations are the bridge between Swift concurrency and other forms of async code. A continuation suspends the current task and provides a callback which resumes the task when called."

> "This pattern comes up all the time, and it has a name: a continuation."

`withCheckedThrowingContinuation` lifts completion blocks with errors up to throwing async Swift functions; `withCheckedContinuation` is its non-throwing counterpart. Pattern: wrap a completion-handler-based call inside `withCheckedThrowingContinuation` and call `continuation.resume(...)` with the result inside the completion handler. For event-driven/delegate APIs, the continuation can be stored as state, used to resume later, then nilled out so it isn't called more than once. When an SDK call still requires a completion handler (e.g. `HKAnchoredObjectQuery`'s `resultsHandler`), use `withCheckedThrowingContinuation` to bridge it; resume the continuation with the result or with a thrown error.

## AsyncSequence and AsyncStream

> "AsyncSequence
> - Type: Protocol
> - Usage: A series of value that are produced over time
> - Introduced: SE-0298 Async/Await: Sequences"

> "An async sequence is just like a normal sequence except that it vends its elements asynchronously. So fetching the next item must be marked with the await keyword, indicating that it's async."

An asynchronous sequence lets you wait for one element of a collection at a time using `for`-`await`-`in`; the loop potentially suspends at the beginning of each iteration while waiting for the next element. You can use your own types in `for`-`await`-`in` by adding conformance to the `AsyncSequence` protocol. Use tasks (which run beginning-to-end) and `AsyncStream` (which can be shared with multiple producers, iterated with `for-await-in`) to order events.

## Strict concurrency checking (SE-0337)

> "Strict concurrency checking: Missing `Sendable` conformances or global-actor annotations are diagnosed. In Swift 6, these will generally be errors; in Swift 5 mode and with nominal declarations visible via `@preconcurrency import` (defined below), these diagnostics will be warnings."

> "Minimal concurrency checking: Missing `Sendable` conformances or global-actor annotations are diagnosed as warnings; on nominal declarations, `@preconcurrency` (defined below) has special effects in this mode which suppress many diagnostics."

SE-0337 is implemented in Swift 5.6 with the `StrictConcurrency` upcoming feature flag implemented in Swift 6.0 and enabled in Swift 6 language mode. Top-level scope concurrency mode is Strict when the module is compiled in Swift 6 mode or later, OR the `-warn-concurrency` flag is used with an earlier language mode, OR the file being parsed is a module interface; otherwise it is Minimal. Imported C declarations belong to a scope with Minimal concurrency checking. Objective-C declarations are always imported as though they were annotated with `@preconcurrency`.

Swift 5.7 introduced a build setting to specify how strictly the compiler checks for Sendability. The article "What's New and How to Migrate" describes the three levels of the Strict Concurrency Checking build setting: "Minimal: Enforce Sendable constraints only where they have been explicitly adopted and perform actor-isolation checking wherever code has adopted concurrency"; "Targeted: Enforce Sendable constraints and perform actor-isolation checking wherever code has adopted concurrency, including code that has explicitly adopted Sendable"; "Complete: Enforce Sendable constraints and actor-isolation checking throughout the entire project or module." Under Minimal, Sendable-related problems are presented as warnings (not errors) in Swift 5 to make them easier to address one by one. Targeted enables Sendable checking for code that has already adopted Swift Concurrency features (async/await, tasks, actors) — e.g. catching captures of non-Sendable values into a newly created task. Complete checking approximates the intended Swift 6 semantics to completely eliminate data races, applying checks to all code in the module. To enable complete concurrency checking when running `swift` or `swiftc` directly at the command line, pass `-strict-concurrency=complete`. To enable complete concurrency checking in an Xcode project, set the "Strict Concurrency Checking" setting to "Complete"; alternatively, `SWIFT_STRICT_CONCURRENCY` can be set to `complete` in an xcconfig file.

## @preconcurrency

> "@preconcurrency
> - Type: attribute
> - Usage: Multiple, all around how code built for Swift 6 interacts with code that has not
> - Introduced: SE-0337 Incremental migration to concurrency checking, SE-0423: Dynamic actor isolation enforcement from non-strict-concurrency contexts"

> "The @preconcurrency attribute is part of the tools that help you incrementally migrate to strict concurrency checking."

> "Like @unchecked Sendable, the @preconcurrency attribute helps you silence concurrency-related warnings without implementing Sendable conformance."

`@preconcurrency` on a nominal declaration indicates the declaration existed before the module fully adopted concurrency, so the compiler should avoid source/ABI breaks. At use sites whose enclosing scope uses Minimal concurrency checking, the compiler suppresses any diagnostics about mismatches in concurrency traits. `@preconcurrency` on `import` reduces the strength of some concurrency-checking violations caused by types imported from that module; useful for importing modules not yet updated with concurrency annotations. With `@preconcurrency import`, the type remains non-`Sendable`, but the Swift 6 error is downgraded to a warning, and the Swift 5 language mode produces no diagnostics at all. The compiler-suggested warning text is: "Add '@preconcurrency' to suppress 'Sendable'-related warnings from module '<some module>'". The compiler warns when `@preconcurrency` is unnecessary, e.g. "'@preconcurrency' attribute on module 'Alamofire' is unused". `@preconcurrency` on a protocol conformance is shorthand that assumes the call is on the actor the conforming type is isolated to and traps if it isn't. "Annotating a protocol conformance with `@preconcurrency` makes it possible to suppress errors about any isolation mismatches" and inserts runtime checks to ensure the static isolation is enforced.

## Swift 6 language mode

> "Swift 6 now includes a new, opt-in language mode that extends Swift's safety guarantees to prevent data races in concurrent code by diagnosing potential data races in your code as compiler errors."

> "The Swift 6 language mode introduces full enforcement of data isolation."

> "By default, Swift 6 enables full data race safety checking."

> "There is a distinction between the *compiler version* and *language mode*. The Swift 6 compiler supports four distinct language modes: \"6\", \"5\", \"4.2\", and \"4\"."

> "The Swift 6 language mode is *opt-in*. Existing projects will not switch to this mode without configuration changes."

The Swift 6 language mode is opt-in: existing projects continue to build with their current language mode, and new projects default to the Swift 5 language mode. When the Swift 6 language mode is enabled, compiler safety checks that were previously optional become required. Adopting the Swift 6 language mode is entirely under your control on a per-target basis. Swift 6 was released on June 11, 2024 during WWDC 2024 and became officially available with Xcode 16. Targets that adopt the Swift 6 language mode have complete checking enabled unconditionally and do not require any settings changes. Swift 6 has improved `Sendable` inference and new compiler analysis for transferring mutable state from one actor to another, which reduces false positives in data-race safety warnings compared to Swift 5.10.

Swift 6 introduces an opt-in language mode that extends Swift's safety guarantees to prevent data races in concurrent code, diagnosing potential data races as compiler errors. Swift 6 ships with a new Synchronization library for low-level concurrency APIs, including atomic operations and a new mutex API. Typed throws lets functions specify the type of error they throw as part of the function signature. Swift 6 includes SE-0414 (region-based isolation), SE-0430 (the `sending` keyword), SE-0423 (Objective-C interop), SE-0420 (`async` functions isolated to the same actor as their caller), SE-0401 (removes actor inference for property wrappers), SE-0412 (global variables required to be safe), and SE-0411 (default values inherit function isolation).

## Swift 6.2 approachable concurrency

> "This document is an official feature vision document. The Language Steering Group has endorsed the goals and basic approach laid out in this document. This endorsement is not a pre-approval of any of the concrete proposals that may come out of this document."

> "Swift 6.2 lowers the barrier to concurrent programming with a set of changes designed to reduce boilerplate and let you write safe concurrent code more naturally"

> "Swift 6.2 changes this philosophy to stay single threaded by default until you choose to introduce concurrency."

> "Approachable Concurrency is an actual thing. It's a build setting in Xcode, not just a statement. It's the result of a vision document, and many Swift 6.2 proposals relate to it."

The vision document defines a three-phase progressive disclosure model: "1. **Write sequential, single-threaded code**. By default, programmers writing executable projects will write sequential code; there is no runtime parallelism, and therefore no data-race safety errors are surfaced to the programmer. 2. **Write asynchronous code without data-race safety errors**. When programmers need functionality that can suspend, they can start introducing basic uses of async/await... 3. **Introduce parallelism to improve performance.** When the programmer is ready to embrace concurrency to get better performance, they can explicitly offload work from the main actor to the cooperative thread pool, leverage tasks and structured concurrency, etc, all while relying on the compiler to prevent mistakes that risk a data race." Swift 6.2's headline concurrency theme is "Approachable Concurrency".

## Default actor isolation (SE-0466)

> "This proposal introduces a new compiler setting for inferring `@MainActor` isolation by default within the module to mitigate false-positive data-race safety errors in sequential code."

> "Default Isolation
> - Type: Concept
> - Usage: Control the implicit default isolation
> - Introduced: SE-0466 Control default actor isolation inference"

> "Default Actor Isolation is a new Swift compiler setting that alters the default behavior of concurrency isolation. Instead of assuming no isolation, like Swift did before, it now assumes that your code should run on the @MainActor unless you say otherwise."

SE-0466 is implemented in Swift 6.2; part of the "Improving the approachability of data-race safety" vision. A new `-default-isolation` compiler flag specifies the default isolation within the module, and a corresponding `SwiftSetting` method specifies the default isolation per target within a Swift package. The change makes unannotated code in the module implicitly isolated to `@MainActor` rather than non-isolated; code imported from other modules is unaffected by the current module's choice of default. The only valid arguments to `-default-isolation` are `MainActor` and `nonisolated`. If no `-default-isolation` flag is specified, the default isolation for the module is `nonisolated`. When the programmer wants concurrency, they can request it explicitly by marking a function or type as `nonisolated` (usable on any declaration as of SE-0449), or define it in a module that doesn't default to main-actor isolation.

When the default actor isolation is specified as `MainActor`, declarations are inferred to be `@MainActor`-isolated by default. Default isolation does NOT apply to: declarations with explicit actor isolation; declarations with inferred actor isolation from a superclass, overridden method, protocol conformance, or member propagation; all declarations inside an `actor` type; declarations that cannot have global actor isolation (typealiases, import statements, enum cases, individual accessors); declarations whose primary definition directly conforms to a protocol that inherits `SendableMetatype`; or types nested within a nonisolated type. The proposal does NOT change the default isolation inference rules for closures. New Xcode 26 projects have "Default Actor Isolation" set to `MainActor` by default; existing projects have it set to `nonisolated`. New projects in Swift 6.2 are set to `@MainActor` isolation by default, while existing projects continue to use the old non-isolated setting. "Changing the default actor isolation for a given module or source file is a source incompatible change".

## nonisolated(nonsending) and @concurrent (SE-0461)

> "This proposal changes the behavior of nonisolated async functions to run on the caller's actor by default, and introduces an explicit way to state that an async function always switches off of an actor to run."

> "Async functions annotated with `nonisolated(nonsending)` will always run on the caller's actor"

> "Async functions can be declared to always switch off of an actor to run using the `@concurrent` attribute"

> "@concurrent
> - Type: annotation
> - Usage: Causes an async function to run on the global executor
> - Introduced: SE-0461 Run nonisolated async functions on the caller's actor by default"

> "nonisolated(nonsending)
> - Type: annotation
> - Usage: Causes an async function to inherit the caller's isolation
> - Introduced: SE-0461 Run nonisolated async functions on the caller's actor by default"

> "When a function is `nonisolated(nonsending)` it means that the function won't cross actor boundaries. Or, in a more practical sense, a `nonisolated(nonsending)` function will run on the caller's actor."

SE-0461 is implemented in Swift 6.2; the upcoming feature flag is `NonisolatedNonsendingByDefault`; the previous proposal is SE-0338. The proposal changes execution semantics of nonisolated async functions to "always run on the caller's actor by default"; nonisolated functions then have consistent execution semantics regardless of sync vs. async. The change is gated behind the `NonisolatedNonsendingByDefault` upcoming feature flag because it can change behavior of existing code. New syntax can be used to explicitly specify execution semantics in any language mode: `nonisolated(nonsending)` and `@concurrent`. `@concurrent` is the current default for nonisolated async functions; `nonisolated(nonsending)` becomes the default when the `NonisolatedNonsendingByDefault` upcoming feature is enabled.

A call to a `nonisolated(nonsending)` async method on a non-Sendable instance from within an actor "continues running on the `self` actor instance"; the non-Sendable value does not leave the actor. The behavior is "accomplished by implicitly passing an optional actor parameter to the async function. The function will run on this actor's executor." `@concurrent` implies `nonisolated` isolation; it's optional to also write an explicit `nonisolated` modifier together with `@concurrent`. It is an error to use `@concurrent` with isolation other than `nonisolated`, including global actors, isolated parameters, and `@isolated(any)`. When an `@concurrent` function is called from a context that can run on an actor, sendable checking is performed on argument and result values. "`@concurrent` cannot be applied to synchronous functions. This is an artificial limitation that could later be lifted if use cases arise."

`@concurrent` makes a function always leave the caller's actor and create its own isolation context — behaving like Swift 6.1 `nonisolated async`. "With `@concurrent` we can ensure that a `nonisolated` function runs on the global executor". "Using `@concurrent` is an explicit declaration to offload work to a background thread. Note that doing so introduces a new isolation domain and will require any state involved to be `Sendable`". `@concurrent` can be applied to any function that doesn't have its isolation explicitly set, including a function defined on a `@MainActor` class or a function defined on an `actor`. `@concurrent` cannot be applied to functions whose isolation is defined explicitly.

## Approachable Concurrency build setting

> "Xcode 26 allows developers to opt-in to several of Swift 6.2's features that will make concurrency more approachable to developers through a compiler setting called 'Approachable Concurrency' or `SWIFT_APPROACHABLE_CONCURRENCY`."

> "In the Swift 6 language mode, there are only two flags 'Approachable Concurrency' changes: `InferIsolatedConformances` and `NonisolatedNonsendingByDefault`."

The build setting key is `SWIFT_APPROACHABLE_CONCURRENCY` and is found by searching "approachable concurrency" or "approachable" in build settings. Setting `SWIFT_APPROACHABLE_CONCURRENCY` to `Yes` for a target opts the target in to all five upcoming features at once. The five features grouped under Approachable Concurrency are: `nonisolated(nonsending)` By Default, Infer Sendable for Methods and Key Path Literals, Infer Isolated Conformances, Global-actor-isolated Types Usability, and Disable Outward Actor Isolation Inference. For Swift 5 language mode packages, the equivalent of Approachable Concurrency requires enabling all five upcoming features: `NonisolatedNonsendingByDefault`, `InferIsolatedConformances`, `InferSendableFromCaptures`, `DisableOutwardActorInference`, `GlobalActorIsolatedTypesUsability`. All approachable-concurrency language changes can be found and enabled under the *Swift Compiler - Concurrency* section of Xcode build settings. Approachable Concurrency is enabled by default for new projects, but you must opt in for existing ones. "Approachable Concurrency is an Xcode-specific build setting that controls a group of compiler flags; from the Swift compiler's perspective there is no such thing as 'Approachable Concurrency'".

`DisableOutwardActorInference` (SE-0401, since Swift 5.9, always enabled in Swift 6 language mode): removes the rule where a property wrapper with global actor isolation could automatically apply that isolation to the entire type using it. `GlobalActorIsolatedTypesUsability` (SE-0434, since Swift 6.0, always enabled in Swift 6 language mode): makes global-actor-isolated types easier to use; lets you access `Sendable` properties more easily, automatically treats certain functions and closures as `@Sendable`, and safely allows capturing non-Sendable values in isolated closures. `InferIsolatedConformances` (SE-0470, since Swift 6.2): allows types isolated to a global actor to conform to protocols in a way limited to their actor's context. `InferSendableFromCaptures` (SE-0418, since Swift 6.0, always enabled in Swift 6 language mode): automatically infers `@Sendable` for methods and key path literals when safe. `NonisolatedNonsendingByDefault` (SE-0461, since Swift 6.2): runs nonisolated async functions on the caller's actor by default unless the function is explicitly marked `@concurrent`.

## Source disagreements

The following disagreements between sources affect how concepts are interpreted; both views are preserved.

- **Whether to enable default `MainActor` isolation today.** Apple's WWDC 2025 talk recommends enabling Approachable Concurrency for all projects and setting default actor isolation to `MainActor` for UI-interacting modules; Donny Wals advocates "when in doubt, isolating to the Main Actor is a good default; switch specific code to `@concurrent` when it needs to run on a background thread". Matt Massicotte states: "Right now, though, I see myself sticking with a `nonisolated` default. I need more experience trying this out with real systems before I make up my mind."

- **Spelling of the `@concurrent` attribute in the vision document vs. the proposal.** The vision document uses `@execution(concurrent)`, while SE-0461 ships the same feature as `@concurrent` and `nonisolated(nonsending)`. The shipping spelling is in SE-0461.
