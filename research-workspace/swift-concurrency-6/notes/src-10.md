---
id: src-10
url: https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/incrementaladoption/
title: Incremental Adoption
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Migrating projects towards the Swift 6 language mode is usually done in stages."
> (SRC: src-10 §Incremental Adoption)

> "Dynamic isolation provides runtime mechanisms you can use as a fallback for describing data isolation."
> (SRC: src-10 §Dynamic Isolation)

> "The `assumeIsolated` method is synchronous and exists to recover isolation information from runtime back into the type-system by preventing execution if the assumption was incorrect."
> (SRC: src-10 §Explicit MainActor Context)

- Swift includes language features and standard library APIs to make incremental adoption of concurrency easier (SRC: src-10 §Incremental Adoption).
- `withCheckedContinuation` is one of a family of continuations that exist to make interfacing non-async and async code possible (SRC: src-10 §Wrapping Callback-Based Functions).
- Dynamic isolation can be essential for interfacing a Swift 6 component with another that has not yet been updated, even within the same module (SRC: src-10 §Dynamic Isolation).
- The `MainActor` type has a `run` method to manually switch isolation in an asynchronous context (SRC: src-10 §Explicit MainActor Context).
- `@preconcurrency` marks isolation as conditional on the client module also having complete checking enabled, preserving source compatibility (SRC: src-10 §Backwards Compatibility).
- Clang's `__attribute__((swift_attr(...)))` mechanism lets C/Objective-C APIs expose Swift concurrency support (SRC: src-10 §C/Objective-C).
- `NS_SWIFT_UI_ACTOR` is equivalent to annotating a type using `@MainActor` in Swift (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).

## Behaviors and patterns

- Callback-based functions can be wrapped into asynchronous versions using continuations (SRC: src-10 §Wrapping Callback-Based Functions).
- Without async wrapping, there is no way for a caller to determine when or on what thread a callback will be invoked without consulting documentation (SRC: src-10 §Wrapping Callback-Based Functions).
- After an async function completes, execution will always resume in the same context it was started in (SRC: src-10 §Wrapping Callback-Based Functions).
- Introducing async code into a project can surface data isolation checking violations (SRC: src-10 §Wrapping Callback-Based Functions).
- Static isolation expressed via annotations is powerful and concise but can be difficult to introduce without updating all dependencies simultaneously (SRC: src-10 §Dynamic Isolation).
- Internal-Only Isolation: keep static `@MainActor` annotations on stored properties internally and use `MainActor.assumeIsolated` inside methods to localize changes within a type (SRC: src-10 §Internal-Only Isolation).
- A disadvantage of internal-only isolation is the type's true isolation requirements remain invisible to clients via public API (SRC: src-10 §Internal-Only Isolation).
- Internal-only isolation should be used only as a temporary solution and only when other options are exhausted (SRC: src-10 §Internal-Only Isolation).
- Usage-Only Isolation: apply static isolation to the type, then use dynamic isolation at usage locations to expand the isolation only where the API is used (SRC: src-10 §Usage-Only Isolation).
- Combining static and dynamic isolation can keep the scope of changes gradual (SRC: src-10 §Usage-Only Isolation).
- Even with static isolation, it can be difficult to determine when `MainActor.run` is truly necessary; it should not be used as a substitute for static isolation (SRC: src-10 §Explicit MainActor Context).
- The ultimate goal is still to apply `@MainActor` statically to types that need it (SRC: src-10 §Explicit MainActor Context).
- The sendability of a closure affects how the compiler infers isolation for its body (SRC: src-10 §Unmarked Sendable Closures).
- A callback closure that crosses isolation boundaries but is missing `@Sendable` violates a critical concurrency invariant (SRC: src-10 §Unmarked Sendable Closures).
- An un-migrated module that fails to mark a closure `@Sendable` results in incorrect actor inference; the code compiles but crashes at runtime (SRC: src-10 §Unmarked Sendable Closures).
- Manually annotating a closure with `@Sendable` prevents the compiler from inferring `MainActor` isolation, requiring a Task at the callsite and an await in the task (SRC: src-10 §Unmarked Sendable Closures).
- The `-disable-dynamic-actor-isolation` compiler flag suppresses all runtime enforcement of dynamic actor isolation for a module (SRC: src-10 §Unmarked Sendable Closures).
- By default, the mechanism actors use to schedule and execute work is system-defined, but it can be overridden with a custom implementation (SRC: src-10 §Integrating DispatchSerialQueue with Actors).
- `DispatchSerialQueue` includes built-in support for serving as an actor's executor (SRC: src-10 §Integrating DispatchSerialQueue with Actors).
- Using `DispatchSerialQueue` as an actor's executor is useful when migrating a type towards the actor model while maintaining compatibility with code that depends on `DispatchQueue` (SRC: src-10 §Integrating DispatchSerialQueue with Actors).
- Static isolation is part of the type system and affects public API (SRC: src-10 §Backwards Compatibility).
- Modules can be migrated in a way that improves their APIs for Swift 6 without breaking existing clients via `@preconcurrency` (SRC: src-10 §Backwards Compatibility).
- The `@preconcurrency` annotation can help with non-Sendable types and protocol conformance isolation mismatches when consuming unmigrated modules (SRC: src-10 §Dependencies).
- Foundation provides annotation macros in `NSObjCRuntime.h` for projects that import Foundation (SRC: src-10 §C/Objective-C).
- Swift concurrency converts threading documentation comments (e.g. "this will always be called on the main thread") into compiler and runtime enforced isolation checks (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).
- A method whose isolation was accidentally inferred as `@MainActor` from an enclosing `NS_SWIFT_UI_ACTOR` type but documents non-main-thread invocation is missing a `nonisolated` annotation (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).
- Swift 6 detects such missing isolation issues automatically by injecting executor checks and crashing at runtime when expectations are violated (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).
- The runtime crash uses `dispatch_assert_queue` to verify the executor matches the expected isolation (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).
- The long-term solution is for the library to add `NS_SWIFT_NONISOLATED` to the affected method (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).
- Until the library is fixed, client code can witness the method using a `nonisolated` override (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).

## Code examples

```swift
// From src-10 §Wrapping Callback-Based Functions
func updateStyle(backgroundColor: ColorComponents, completionHandler: @escaping () -> Void) {
    // ...
}
```

```swift
// From src-10 §Wrapping Callback-Based Functions
func updateStyle(backgroundColor: ColorComponents) async {
    await withCheckedContinuation { continuation in
        updateStyle(backgroundColor: backgroundColor) {
            // ... do some work here ...

            continuation.resume()
        }
    }
}
```

```swift
// From src-10 §Wrapping Callback-Based Functions
await updateStyle(backgroundColor: color)
// style has been updated
```

```swift
// From src-10 §Internal-Only Isolation — initial static @MainActor approach
@MainActor
class WindowStyler {
    private var backgroundColor: ColorComponents

    func applyStyle() {
        // ...
    }
}
```

```swift
// From src-10 §Internal-Only Isolation — internalized dynamic isolation
class WindowStyler {
    @MainActor
    private var backgroundColor: ColorComponents

    func applyStyle() {
        MainActor.assumeIsolated {
            // use and interact with other `MainActor` state
        }
    }
}
```

```swift
// From src-10 §Usage-Only Isolation
@MainActor
class WindowStyler {
    // ...
}

class UIStyler {
    @MainActor
    private let windowStyler: WindowStyler

    func applyStyle() {
        MainActor.assumeIsolated {
            windowStyler.applyStyle()
        }
    }
}
```

```swift
// From src-10 §Explicit MainActor Context
// type that should be MainActor, but has not been updated yet
class PersonalTransportation {
}

await MainActor.run {
    // isolated to the MainActor here
    let transport = PersonalTransportation()

    // ...
}
```

```swift
// From src-10 §Unmarked Sendable Closures — pre-Swift 6 module without @Sendable
// definition within a pre-Swift 6 module
extension JPKJetPack {
    // Note the lack of a @Sendable annotation
    static func jetPackConfiguration(_ callback: @escaping () -> Void) {
        // Can potentially cross isolation domains
    }
}

@MainActor
class PersonalTransportation {
    func configure() {
        JPKJetPack.jetPackConfiguration {
            // MainActor isolation will be inferred here
            self.applyConfiguration()
        }
    }

    func applyConfiguration() {
    }
}
```

```swift
// From src-10 §Unmarked Sendable Closures — manual @Sendable workaround
@MainActor
class PersonalTransportation {
    func configure() {
        JPKJetPack.jetPackConfiguration { @Sendable in
            // Sendable closures do not infer actor isolation,
            // making this context non-isolated
            Task {
                await self.applyConfiguration()
            }
        }
    }

    func applyConfiguration() {
    }
}
```

```swift
// From src-10 §Integrating DispatchSerialQueue with Actors
actor LandingSite {
    private let queue = DispatchSerialQueue(label: "something")

    nonisolated var unownedExecutor: UnownedSerialExecutor {
        queue.asUnownedSerialExecutor()
    }

    func acceptTransport(_ transport: PersonalTransportation) {
        // this function will be running on queue
    }
}
```

```swift
// From src-10 §Backwards Compatibility
@preconcurrency @MainActor
public class WindowStyler {
    // ...
}
```

```none
// From src-10 §C/Objective-C — Clang swift_attr macros
__attribute__((swift_attr(“@Sendable”)))
__attribute__((swift_attr(“@_nonSendable”)))
__attribute__((swift_attr("nonisolated")))
__attribute__((swift_attr("@UIActor")))
__attribute__((swift_attr("sending")))

__attribute__((swift_async(none)))
__attribute__((swift_async(not_swift_private, COMPLETION_BLOCK_INDEX))
__attribute__((swift_async(swift_private, COMPLETION_BLOCK_INDEX)))
__attribute__((__swift_async_name__(NAME)))
__attribute__((swift_async_error(none)))
__attribute__((__swift_attr__("@_unavailableFromAsync(message: \"" msg "\")")))
```

```none
// From src-10 §C/Objective-C — Foundation NSObjCRuntime.h macros
NS_SWIFT_SENDABLE
NS_SWIFT_NONSENDABLE
NS_SWIFT_NONISOLATED
NS_SWIFT_UI_ACTOR
NS_SWIFT_SENDING

NS_SWIFT_DISABLE_ASYNC
NS_SWIFT_ASYNC(COMPLETION_BLOCK_INDEX)
NS_REFINED_FOR_SWIFT_ASYNC(COMPLETION_BLOCK_INDEX)
NS_SWIFT_ASYNC_NAME
NS_SWIFT_ASYNC_NOTHROW
NS_SWIFT_UNAVAILABLE_FROM_ASYNC(msg)
```

```objc
// From src-10 §Dealing with missing isolation annotations in Objective-C libraries
NS_SWIFT_UI_ACTOR
@protocol NSJetPack // fictional protocol
  // ...
@end
```

```objc
// From src-10 §Dealing with missing isolation annotations in Objective-C libraries
NS_SWIFT_UI_ACTOR // SDK author annotated using MainActor in recent SDK audit
@protocol NSJetPack // fictional protocol
/* Return YES if this jetpack supports flying at really high altitude!

 JetPackKit invokes this method at a variety of times, and not always on the main thread. For example, ...
*/
@property(readonly) BOOL supportsHighAltitude;

@end
```

```swift
// From src-10 §Dealing with missing isolation annotations in Objective-C libraries — runtime crash example
@MainActor
final class MyJetPack: NSJetPack {
  override class var supportsHighAltitude: Bool { // runtime crash in Swift 6 mode
    true
  }
}
```

```none
// From src-10 §Dealing with missing isolation annotations in Objective-C libraries — backtrace
* thread #5, queue = 'com.apple.root.default-qos', stop reason = EXC_BREAKPOINT (code=1, subcode=0x1004f8a5c)
  * frame #0: 0x00000001004..... libdispatch.dylib`_dispatch_assert_queue_fail + 120
    frame #1: 0x00000001004..... libdispatch.dylib`dispatch_assert_queue + 196
    frame #2: 0x0000000275b..... libswift_Concurrency.dylib`swift_task_isCurrentExecutorImpl(swift::SerialExecutorRef) + 280
    frame #3: 0x0000000275b..... libswift_Concurrency.dylib`Swift._checkExpectedExecutor(_filenameStart: Builtin.RawPointer, _filenameLength: Builtin.Word, _filenameIsASCII: Builtin.Int1, _line: Builtin.Word, _executor: Builtin.Executor) -> () + 60
    frame #4: 0x00000001089..... MyApp.debug.dylib`@objc static JetPack.supportsHighAltitude.getter at <compiler-generated>:0
    ...
    frame #10: 0x00000001005..... libdispatch.dylib`_dispatch_root_queue_drain + 404
    frame #11: 0x00000001005..... libdispatch.dylib`_dispatch_worker_thread2 + 188
    frame #12: 0x00000001005..... libsystem_pthread.dylib`_pthread_wqthread + 228
```

```objc
// From src-10 §Dealing with missing isolation annotations in Objective-C libraries — library-side fix
// Solution in the library providing the API:
@property(readonly) BOOL supportsHighAltitude NS_SWIFT_NONISOLATED;
```

```swift
// From src-10 §Dealing with missing isolation annotations in Objective-C libraries — client-side workaround
// Solution in adopting client code, wishing to run in Swift 6 mode:
@MainActor
final class MyJetPack: NSJetPack {
  // Correct
  override nonisolated class var supportsHighAltitude: Bool {
    true
  }
}
```

## Caveats and pitfalls

- "You have to take care to *resume* the continuation *exactly once*. If you miss invoking it, the calling task will remain suspended indefinitely. On the other hand, resuming a checked continuation more than once will cause an expected crash, protecting you from undefined behavior."
  (SRC: src-10 §Wrapping Callback-Based Functions)
- "It is not possible for the compiler to detect or diagnose the *lack* of compiler-visible information."
  (SRC: src-10 §Unmarked Sendable Closures)
- "This flag should be used with caution. Disabling these runtime checks will permit data isolation violations." (regarding `-disable-dynamic-actor-isolation`)
  (SRC: src-10 §Unmarked Sendable Closures)
- Internal-only isolation hides true isolation requirements from clients; use only as a temporary solution after exhausting other options (SRC: src-10 §Internal-Only Isolation).
- `MainActor.run` should not be used as a substitute for expressing isolation requirements statically; the goal remains to apply `@MainActor` to the type (SRC: src-10 §Explicit MainActor Context).
- An unmarked-`@Sendable` callback that actually crosses isolation domains causes code that "will compile without issue but crash at runtime" (SRC: src-10 §Unmarked Sendable Closures).
- Leaving missing-annotation issues un-diagnosed could lead to actual hard-to-detect data races and undermine Swift 6's promise about data-race safety (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries).
- "When encountering such an issue, and by investigating the documentation and API annotations you determine something was incorrectly annotated, the best way to resolve the root cause of the problem is to report the issue back to the library maintainer."
  (SRC: src-10 §Dealing with missing isolation annotations in Objective-C libraries)

## Related claims worth verifying

- Source links to "Crossing Isolation Boundaries" in CommonProblems for understanding data isolation violations (SRC: src-10 §Wrapping Callback-Based Functions). Likely needs another source.
- Source links to "Non-Sendable-Types" and "Protocol-Conformance-Isolation-Mismatch" in CommonProblems for `@preconcurrency` usage (SRC: src-10 §Dependencies). Likely needs another source.
- Source references the Swift concurrency continuations documentation page but does not enumerate all continuation types (SRC: src-10 §Wrapping Callback-Based Functions). Likely needs another source.
