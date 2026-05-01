---
id: src-13
url: https://github.com/swiftlang/swift-evolution/blob/main/visions/approachable-concurrency.md
title: Improving the approachability of data-race safety (Approachable Concurrency Vision)
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "This document is an official feature vision document. The Language Steering Group has endorsed the goals and basic approach laid out in this document. This endorsement is not a pre-approval of any of the concrete proposals that may come out of this document."
> (SRC: src-13 §Introduction)

- Swift's built-in support for concurrency has three goals: (1) extend memory safety guarantees to low-level data races, (2) maintain progressive disclosure for non-concurrent code and make basic use of concurrency simple and easy, (3) make advanced uses of concurrency to improve performance natural to accomplish and reason about (SRC: src-13 §Introduction).
- The Swift 6 language mode provides a baseline of correctness that meets the first goal, but sometimes at the cost of the second, and it can be frustrating to adopt (SRC: src-13 §Introduction).
- The vision focuses on two primary use cases: (1) simple situations where programmers aren't intending to use concurrency at all, and (2) adapting an existing code base that uses concurrency libraries which predate Swift's native concurrency model (SRC: src-13 §Introduction).
- A key tenet is to drastically reduce the number of explicit concurrency annotations necessary in projects that aren't trying to leverage parallelism for performance (SRC: src-13 §Introduction).

### Three-phase progressive disclosure model (verbatim)

> "As we see it, there should be three phases on the progressive disclosure path for concurrency:"
> (SRC: src-13 §Introduction)

> "1. **Write sequential, single-threaded code**. By default, programmers writing executable projects will write sequential code; there is no runtime parallelism, and therefore no data-race safety errors are surfaced to the programmer."
> (SRC: src-13 §Introduction)

> "2. **Write asynchronous code without data-race safety errors**. When programmers need functionality that can suspend, they can start introducing basic uses of async/await. Programmers won't have to confront data-race safety at this point, because they aren't yet introducing parallelism into their code. This is an important distinction, because there are many library APIs that perform work asynchronously, but they don't need to use the programmer's shared mutable state from a concurrent task. In these cases, programmers don't have to understand data-race safety just to call an async API."
> (SRC: src-13 §Introduction)

> "3. **Introduce parallelism to improve performance.** When the programmer is ready to embrace concurrency to get better performance, they can explicitly offload work from the main actor to the cooperative thread pool, leverage tasks and structured concurrency, etc, all while relying on the compiler to prevent mistakes that risk a data race."
> (SRC: src-13 §Introduction)

### Single-threaded code (canonical definition)

> "A lot of code is effectively 'single-threaded'. For example, most executables, such as apps, command-line tools, and scripts, start running on the main actor and just stay there unless some part of the code actually does something concurrent (like creating a `Task`). If there isn't any use of concurrency, the entire program will run sequentially, and there's no risk of data races — every concurrency diagnostic is necessarily a false positive!"
> (SRC: src-13 §Mitigating false positive data-race safety errors in sequential code)

> "The easiest and best way to model single-threaded code is with a global actor. Everything on a global actor runs sequentially, and code that isn't isolated to that actor can't access its data. All programs start running on the global actor `MainActor`, and if everything in the program is isolated to the main actor, there shouldn't be any concurrency errors."
> (SRC: src-13 §Single-threaded code and its challenges under Swift 6)

### Default actor isolation (canonical definition)

> "We believe that the right solution to these problems is to allow code to opt in to being 'single-threaded' by default, on a module-by-module basis. This would change the default isolation rule for unannotated code in the module: rather than being non-isolated, and therefore having to deal with the presumption of concurrency, the code would instead be implicitly isolated to `@MainActor`. Code imported from other modules would be unaffected by the current module's choice of default."
> (SRC: src-13 §Allowing modules to default to being "single-threaded")

> "When the programmer really wants concurrency, they can request it explicitly by marking a function or type as `nonisolated` (which can be used on any declaration as of [SE-0449](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0449-nonisolated-for-global-actor-cutoff.md)), or they can define it in a module that doesn't default to main-actor isolation. This doesn't fundamentally change anything about Swift's isolation model; it just flips the default, effectively creating a model in which code is single-threaded except where it explicitly requests concurrency."
> (SRC: src-13 §Allowing modules to default to being "single-threaded")

### nonisolated(nonsending) / @concurrent (canonical definitions)

> "Changing the default execution semantics of nonisolated async functions to run wherever they are called better facilitates progressive disclosure of concurrency. This default allows functions to leverage suspension without forcing callers to cross an isolation boundary and imposing data-race safety checks on arguments and results. A lot of basic asynchronous code can be written correctly and efficiently with only the ability to suspend."
> (SRC: src-13 §Easing the introduction of basic async code)

> "When an async function needs to always run off of an actor, the API author can still specify that with a new `@execution(concurrent)` annotation on the function. This provides a better default for most cases while still maintaining the ease of specifying that an async function switches off of an actor to run."
> (SRC: src-13 §Easing the introduction of basic async code)

- Note: the vision document uses the spelling `@execution(concurrent)`; the proposal it links (SE-0461) ultimately ships this as `@concurrent`, and the new "run on caller" semantics correspond to `nonisolated(nonsending)` (SRC: src-13 §Easing the introduction of basic async code).

### Isolated conformance (canonical concept)

> "When a type is isolated to a global actor, its methods will be isolated by default. Normally, these methods would not be legal implementations of nonisolated protocol requirements. When Swift recognizes this, it can simply treat the conformance as isolated to that global actor. This is a kind of *isolated conformance*, which will be a new concept in the language."
> (SRC: src-13 §Isolated conformances)

## Behaviors and patterns

- Whole-program analysis ("if nothing in the program uses concurrency, suppress all concurrency diagnostics") was rejected because it scales poorly, makes first adoption of concurrency extremely painful (a tidal wave of errors in unchanged code), and breaks down once any imported library uses concurrency (SRC: src-13 §Mitigating false positive data-race safety errors in sequential code).
- The chosen approach: locally state the assumption that sequential parts of the program are single-threaded; Swift then knows those parts run sequentially and can prove there are no data races, while still preventing concurrent parts from accessing the single-threaded bits (SRC: src-13 §Mitigating false positive data-race safety errors in sequential code).
- Swift 6 defaults to a presumption of concurrency: if a function or type is not annotated or inferred to be isolated, it is treated as non-isolated, meaning it can be used concurrently (SRC: src-13 §Single-threaded code and its challenges under Swift 6).
- False-positive cases under the Swift 6 default for single-threaded code include: global and static variables; conformances of main-actor-isolated types to non-isolated protocols; class deinitializers; overrides of non-isolated superclass methods in a main-actor-isolated subclass; calls to main-actor-isolated functions from the platform SDK (SRC: src-13 §Single-threaded code and its challenges under Swift 6).
- A mutable global variable (or an immutable one storing a non-Sendable value) is only memory-safe if used in a single-threaded way; under Swift 6's default, such a variable must be explicitly isolated to a global actor like `@MainActor`, which then forces every transitive caller to be `@MainActor` too — leading many programmers to reflexively write `@MainActor` everywhere (SRC: src-13 §Single-threaded code and its challenges under Swift 6).
- Making a module default to main-actor isolation directly fixes several false-positive cases: global variables default to being isolated to the main actor; module functions default to main-actor isolation, allowing them to freely use isolated globals and main-actor-isolated SDK APIs (SRC: src-13 §Allowing modules to default to being "single-threaded").
- Executable targets (command-line tools, scripts, UI programs) tend to center around the main actor and would be greatly improved by adopting a single-threaded model by default; the vision argues executable targets should default to inferring main actor isolation (SRC: src-13 §Default concurrency rules for executable and library modules).
- Libraries are different: most library functions are meant to be usable from any context and avoid global/shared mutable state; library targets should default to `nonisolated` the same way they do today in Swift 6 (SRC: src-13 §Default concurrency rules for executable and library modules).
- Specific libraries can still opt to default to the main actor (e.g. UI widget libraries, or libraries used for code organization within an executable project) (SRC: src-13 §Default concurrency rules for executable and library modules).
- Permanent language dialects can harm readability, usability, tooling, and portability; the vision judges this particular dialect's costs to be modest and manageable because it only affects isolation of declarations, doesn't depend on platform, and most IDE services don't need to know surrounding isolation (SRC: src-13 §Risks of a language dialect).
- Isolated conformances are less flexible than nonisolated conformances: generic types/functions from nonisolated modules (including all current declarations) will still be interpreted as requiring nonisolated conformances, so they can't be called with a type that only has an isolated conformance (SRC: src-13 §Isolated conformances).
- Generic types/functions in single-threaded modules will default to allowing conformances isolated to the module's default global actor; since those functions are themselves isolated to that global actor, they have no problem using those conformances (SRC: src-13 §Isolated conformances).
- A generic function should be able to declare that it accepts an isolated conformance; it would then be restricted to using the conformance from the current concurrency domain — like a "non-sendable conformance" — useful for generic libraries such as the standard library (SRC: src-13 §Isolated conformances).
- Class-related diagnostics for data-race safety: sendability of a class must match its superclass; sendable non-isolated classes must have sendable stored properties; an isolated class's superclass must be non-isolated or isolated to the same global actor; an override must have the same isolation as the declaration it overrides (SRC: src-13 §Isolated subclasses and overrides).
- SE-0434 changed the rules to allow global-actor-isolated classes to inherit from non-sendable classes (the subclass remains non-sendable); the vision proposes revising SE-0434 to drop override restrictions for these classes by imposing initializer restrictions in the subclass (SRC: src-13 §Isolated subclasses and overrides).
- Global-actor-isolated classes inheriting from nonisolated sendable classes can't easily benefit from the same relaxation — the only safe path seen is to prevent reference conversion of the subclass to its sendable superclass type, which is likely too restrictive to be widely useful (SRC: src-13 §Isolated subclasses and overrides).
- SE-0338 specified that nonisolated async functions never run on an actor's executor, to prevent unnecessary serialization/contention and main-actor overhang; the vision argues this undermines progressive disclosure because it imposes data-race safety errors when calling such APIs with non-Sendable arguments from the main actor (SRC: src-13 §Easing the introduction of basic async code).
- Many library APIs have transitioned to using isolated parameters so that an async API runs on the caller by default (SRC: src-13 §Easing the introduction of basic async code).
- The current model creates inconsistent meaning for `nonisolated`: nonisolated synchronous functions run in the caller's isolation domain, while nonisolated async functions always switch off the caller's actor — conflating actor isolation with the ability to suspend (SRC: src-13 §Easing the introduction of basic async code).
- Migrating from SE-0338 semantics is delicate; the change creates an intermediate state where the semantics of a nonisolated async function depend on the build settings of the module — to be alleviated with a careful migration design (SRC: src-13 §Easing the introduction of basic async code).
- Introducing async/await into an existing codebase is hard incrementally because the language doesn't provide tools to bridge between synchronous and asynchronous code; sometimes a new unstructured task suffices, sometimes it doesn't (e.g. when sync code needs the async result), and propagating `async` is not always possible because the function signature may live in a library you don't own (SRC: src-13 §Bridging between synchronous and asynchronous code).
- Using actors in heavy main-actor programs forces async/await because all interactions with an actor must be done asynchronously from outside the actor, significantly restricting actor utility in existing codebases (SRC: src-13 §Bridging between synchronous and asynchronous code).
- Tools like `DispatchQueue.asyncAndWait` provide a limited way to wait on async work but come with serious tradeoffs (tying up system resources, possible deadlocks); Swift's actor re-entrancy and lack of strict FIFO offer opportunity to mitigate deadlock risks for similar future tools in the language (SRC: src-13 §Bridging between synchronous and asynchronous code).
- SE-0423 introduced dynamic actor-isolation assertions injected by the compiler at boundaries between data-race-safe and unsafe code; effective for catching missing `@Sendable` annotations but painful when clients migrate before their dependencies (SRC: src-13 §Mitigating runtime assertions due to isolation mismatches).
- Some SE-0423 runtime crashes are false positives (the function doesn't actually access actor-isolated state); these can be elided by analyzing the function implementation (SRC: src-13 §Mitigating runtime assertions due to isolation mismatches).
- For genuine data races flagged at runtime, the language could help by (a) enqueuing a job that calls the function on the actor instead of calling it directly (only works when no return value), or (b) using SE-0297's import-as-async heuristic to import completion handlers as `@Sendable` so the compiler diagnoses access to actor-isolated state in them (SRC: src-13 §Mitigating runtime assertions due to isolation mismatches).
- All language changes with source-compatibility impact in this vision can be automatically migrated while preserving semantics; source-incompatible portions are gated behind upcoming feature flags, enabled by default in a future 6.x language mode — except the per-module setting to infer main actor by default (SRC: src-13 §Automatic migration).
- A "migration build" can be performed with one or more upcoming language features (or a specific language mode) enabled, offering source-code changes that allow the compiler to build the project without errors and without changing semantics (SRC: src-13 §Automatic migration).

## Code examples

```swift
// From src-13 §Single-threaded code and its challenges under Swift 6
class AudioManager {
  @MainActor
  static let shared = AudioManager()
  
  func playSound() { ... }
}

class Model {
  func play() {
    AudioManager.shared.playSound() // error: Main actor-isolated static property 'shared' can not be referenced from a nonisolated context
  }
}
```

```swift
// From src-13 §Single-threaded code and its challenges under Swift 6
class AudioManager {
  static let shared = AudioManager() // error: Static property 'shared' is not concurrency-safe because non-'Sendable' type 'AudioManager' may have shared mutable state
}
```

## Caveats and pitfalls

- "Because main actor isolation is so common, many programmers have resorted to reflexively writing `@MainActor` everywhere, an onerous annotation burden that goes against Swift's goals of making the simplest things easy."
  (SRC: src-13 §Single-threaded code and its challenges under Swift 6)
- "Because the default programming model presumes concurrency, it is also hard on programmers who haven't yet learned about concurrent programming, because they are confronted with the concept of data-race safety and actor isolation too early simply by using these basic language features."
  (SRC: src-13 §Single-threaded code and its challenges under Swift 6)
- "Actor-isolated types cannot easily conform to protocols that aren't aware of that isolation: they can declare the conformance, but it's often impossible to write a useful implementation because the value's properties will not be available... the only fixes are to change the protocol, avoid all the isolated storage, or dangerously assert (with `assumeIsolated`) that the method is only used dynamically from the right actor."
  (SRC: src-13 §Single-threaded code and its challenges under Swift 6)
- "Moving code from a single-threaded module to a nonisolated module might be somewhat more arduous... when the programmer is not trying to generalize the code to use concurrency, this could be frustrating."
  (SRC: src-13 §Risks of a language dialect)
- "Many programmers have internalized the SE-0338 semantics, and making this change several years after SE-0338 was accepted creates an unfortunate intermediate state where it's difficult to understand the semantics of a nonisolated async function without understanding the build settings of the module you're writing code in."
  (SRC: src-13 §Easing the introduction of basic async code)
- "[`DispatchQueue.asyncAndWait`-style] tools come with serious tradeoffs, including tying up limited system resources and introducing the possibility for deadlocks."
  (SRC: src-13 §Bridging between synchronous and asynchronous code)
- "[SE-0423] checks are effective at identifying missing `@Sendable` annotations, but they also make Swift 6 adoption painful for clients when they migrate before their dependencies."
  (SRC: src-13 §Mitigating runtime assertions due to isolation mismatches)

## Related claims worth verifying

- Vision references SE-0449 "nonisolated for global actor cutoff" as enabling `nonisolated` on any declaration but does not detail it (SRC: src-13 §Allowing modules to default to being "single-threaded"). Likely needs another source.
- Vision points to SE-0461 (proposal for changing async function isolation) for full details on the new run-on-caller default and `@execution(concurrent)` / `@concurrent` (SRC: src-13 §Easing the introduction of basic async code). Likely needs another source.
- Vision references SE-0434 (global-actor-isolated types usability) for the rule allowing global-actor-isolated classes to inherit from non-sendable classes; full rules not restated here (SRC: src-13 §Isolated subclasses and overrides). Likely needs another source.
- Vision references SE-0297 "Concurrency Interoperability with Objective-C" import-as-async heuristic but does not detail it (SRC: src-13 §Mitigating runtime assertions due to isolation mismatches). Likely needs another source.
- Vision references SE-0423 dynamic actor-isolation enforcement but does not detail the full mechanism (SRC: src-13 §Mitigating runtime assertions due to isolation mismatches). Likely needs another source.
- Task ordering and actor re-entrancy pain points are explicitly out of scope and warrant a separate exploration (SRC: src-13 §What's not in this vision). Likely needs another source.
- Diagnostics and documentation improvements are out of scope of evolution review but part of the implementation effort (SRC: src-13 §What's not in this vision). Likely needs another source.
