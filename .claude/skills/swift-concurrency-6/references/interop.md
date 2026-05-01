# Interop

Bridging Swift concurrency to existing Objective-C APIs, completion handlers, delegates, and Combine pipelines.

## Bridging completion handlers via continuations

Callback-based functions can be wrapped into asynchronous versions using continuations. The pattern wraps a completion-handler call inside `withCheckedThrowingContinuation` and resumes the continuation with the result inside the completion handler. For Combine pipelines that emit a single output, a `singleOutput()` async extension on `Publisher` can be implemented using `withCheckedThrowingContinuation` and `sink`.

> "You have to take care to *resume* the continuation *exactly once*. If you miss invoking it, the calling task will remain suspended indefinitely. On the other hand, resuming a checked continuation more than once will cause an expected crash, protecting you from undefined behavior."

## Objective-C interop

In SDKs that support Swift concurrency, frameworks add `async`-`await` versions of most functions that previously took completion handlers; updating call sites to those versions removes completion handlers. As of Swift 5.5, the Swift compiler automatically generates async alternatives for completion-handler APIs imported from Objective-C. The compiler also generates async alternatives for delegate methods that pass a completion handler to you. Clang's `__attribute__((swift_attr(...)))` mechanism lets C/Objective-C APIs expose Swift concurrency support. Foundation provides annotation macros in `NSObjCRuntime.h` for projects that import Foundation. `NS_SWIFT_UI_ACTOR` is equivalent to annotating a type using `@MainActor` in Swift. Nonisolated functions imported from Objective-C that match the SE-0297 import-as-async heuristic will implicitly be imported as `nonisolated(nonsending)`.

A method whose isolation was accidentally inferred as `@MainActor` from an enclosing `NS_SWIFT_UI_ACTOR` type but documents non-main-thread invocation is missing a `nonisolated` annotation. Swift 6 detects such missing isolation issues automatically by injecting executor checks and crashing at runtime when expectations are violated. The runtime crash uses `dispatch_assert_queue` to verify the executor matches the expected isolation. Until the library is fixed, client code can witness the method using a `nonisolated` override. The long-term solution is for the library to add `NS_SWIFT_NONISOLATED` to the affected method.

## AsyncStream

The Swift concurrency system includes "more 'Combine-like' ways to emit dynamic streams of values over time (such as async sequences and streams)" beyond single-output adaptation.
