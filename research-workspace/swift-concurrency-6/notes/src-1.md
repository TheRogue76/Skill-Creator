---
id: src-1
url: https://developer.apple.com/documentation/swift/concurrency
title: Concurrency | Apple Developer Documentation
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Perform asynchronous and parallel operations."
> (SRC: src-1 §Concurrency)

## Behaviors and patterns

- The Concurrency landing page is organized into the following top-level sections: Essentials, Tasks, Asynchronous Sequences, Continuations, Actors, Task-Local Storage, Executors, and Deprecated (SRC: src-1 §Concurrency).

## Related claims worth verifying

- "Essentials" links to `code-along-elevating-an-app-with-swift-concurrency`, `updating-an-app-to-use-strict-concurrency`, and `updating_an_app_to_use_swift_concurrency`, but the landing page itself contains no prose for them (SRC: src-1 §Essentials). Likely needs another source.
- "Tasks" lists `Task`, `TaskGroup`, `withTaskGroup(of:returning:isolation:body:)`, `ThrowingTaskGroup`, `withThrowingTaskGroup(of:returning:isolation:body:)`, `TaskPriority`, `DiscardingTaskGroup`, `withDiscardingTaskGroup(returning:isolation:body:)`, `ThrowingDiscardingTaskGroup`, `withThrowingDiscardingTaskGroup(returning:isolation:body:)`, and `UnsafeCurrentTask` as references with no inline description (SRC: src-1 §Tasks). Likely needs another source.
- "Asynchronous Sequences" lists `AsyncSequence`, `AsyncStream`, and `AsyncThrowingStream` as references with no inline description (SRC: src-1 §Asynchronous Sequences). Likely needs another source.
- "Continuations" lists `CheckedContinuation`, `withCheckedContinuation(isolation:function:_:)`, `withCheckedThrowingContinuation(isolation:function:_:)`, `UnsafeContinuation`, `withUnsafeContinuation(isolation:_:)`, `UnsafeThrowingContinuation`, and `withUnsafeThrowingContinuation(isolation:_:)` as references with no inline description (SRC: src-1 §Continuations). Likely needs another source.
- "Actors" lists `Sendable`, `Actor`, `AnyActor`, `MainActor`, `GlobalActor`, `SendableMetatype`, `ConcurrentValue`, `UnsafeSendable`, `UnsafeConcurrentValue`, `isolation()`, and `extractIsolation(_:)` as references with no inline description (SRC: src-1 §Actors). Likely needs another source.
- "Task-Local Storage" lists `TaskLocal` and `TaskLocal()` as references with no inline description (SRC: src-1 §Task-Local Storage). Likely needs another source.
- "Executors" lists `Executor`, `ExecutorJob`, `SerialExecutor`, `TaskExecutor`, `PartialAsyncTask`, `UnownedJob`, `JobPriority`, `UnownedSerialExecutor`, `UnownedTaskExecutor`, `globalConcurrentExecutor`, and `withTaskExecutorPreference(_:isolation:operation:)` as references with no inline description (SRC: src-1 §Executors). Likely needs another source.
- "Deprecated" lists `Job` as a reference with no inline description (SRC: src-1 §Deprecated). Likely needs another source.

## Access note

The fetched page is an index/landing page consisting of section headings and `doc://` reference links to subpages. The only prose on the page is the one-line description "Perform asynchronous and parallel operations." Detailed explanations, code examples, and caveats live on linked subpages that are not included in this source (SRC: src-1 §Concurrency).
