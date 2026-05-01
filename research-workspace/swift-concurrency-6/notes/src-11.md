---
id: src-11
url: https://www.swift.org/blog/swift-6.2-released/
title: Swift 6.2 Released | Swift.org
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Swift 6.2 lowers the barrier to concurrent programming with a set of changes designed to reduce boilerplate and let you write safe concurrent code more naturally"
> (SRC: src-11 §Approachable Concurrency)

> "Run your code on the main thread without explicit `@MainActor` annotations using the new option to isolate code to the main actor by default."
> (SRC: src-11 §Single-threaded by default)

> "Write async code without concurrent access to mutable state."
> (SRC: src-11 §Intuitive async functions)

> "`async` functions run in the caller's execution context, even when called on the main actor."
> (SRC: src-11 §Intuitive async functions)

> "Introduce code that runs concurrently using the new `@concurrent` attribute. This makes it clear when you want code to remain serialized on actor, and when code may run in parallel."
> (SRC: src-11 §Opting into concurrency)

- Swift 6.2's headline concurrency theme is "Approachable Concurrency" (SRC: src-11 §Approachable Concurrency)
- New default isolation option isolates code to the main actor by default, removing the need for explicit `@MainActor` annotations (SRC: src-11 §Single-threaded by default)
- The default-isolation MainActor mode is "ideal for scripts, UI code, and other executable targets" (SRC: src-11 §Single-threaded by default)
- Previously, `nonisolated async` methods always switched to the global executor managing the concurrent thread pool (SRC: src-11 §Intuitive async functions)
- An upcoming feature in Swift 6.2 changes `nonisolated async` behavior so async functions run in the caller's execution context, even when called on the main actor (SRC: src-11 §Intuitive async functions)
- New `@concurrent` attribute opts a function into running on the concurrent thread pool, distinguishing serialized-on-actor code from parallel code (SRC: src-11 §Opting into concurrency)

## Behaviors and patterns

- Concurrency goal stated: "write data-race free code with less annotation overhead, provide more predictable behavior for async code, while still allowing you to introduce concurrency when you need it" (SRC: src-11 §Approachable Concurrency)
- Compiler flag `-default-isolation MainActor` sets the default isolation for a module/target to the main actor (SRC: src-11 §Single-threaded by default)
- `@concurrent` is used on async methods to perform work "on the concurrent thread pool to keep the main actor free while decoding large images" (SRC: src-11 §Opting into concurrency)
- Migration tooling helps identify code patterns that will no longer compile or change behavior when an upcoming feature is enabled, surfacing them as warnings (SRC: src-11 §Migration to upcoming features)
- Migration tooling provides fix-its to update code automatically to preserve its existing behavior under upcoming features (SRC: src-11 §Migration to upcoming features)
- Enhanced async debugging: Swift 6.2 provides robust async stepping in LLDB and surfaces task context information at breakpoints (SRC: src-11 §Enhanced async debugging)
- "Named tasks: Assign human-readable names when creating tasks, which are surfaced in the task context in debugging and profiling tools." (SRC: src-11 §Enhanced async debugging)
- New `Subprocess` package: "Swift 6.2 introduces a new `Subprocess` package offering a streamlined, concurrency-friendly API" (SRC: src-11 §Subprocess)
- Foundation gains a modern `NotificationCenter` API using concrete notification types instead of strings and untyped dictionaries (SRC: src-11 §Foundation)
- "Notification types also specify whether they're posted synchronously on the main actor or asynchronously through a conformance to MainActorMessage or AsyncMessage, which eliminates concurrency errors when working with main actor notifications." (SRC: src-11 §Foundation)
- Observation: "Swift 6.2 enables streaming transactional state changes of observable types using the new Observations async sequence type" (SRC: src-11 §Observation)

## Code examples

```swift
// From src-11 §Approachable Concurrency
// In '-default-isolation MainActor' mode

struct Image {
  // The image cache is safe because it's protected
  // by the main actor.
  static var cachedImage: [URL: Image] = [:]

  static func create(from url: URL) async throws -> Image {
    if let image = cachedImage[url] {
      return image
    }

    let image = try await fetchImage(at: url)

    cachedImage[url] = image
    return image
  }

  // Fetch the data from the given URL and decode it.
  // This is performed on the concurrent thread pool to
  // keep the main actor free while decoding large images.
  @concurrent
  static func fetchImage(at url: URL) async throws -> Image {
    let (data, _) = try await URLSession.shared.data(from: url)
    return await decode(data: data)
  }
}
```

## Related claims worth verifying

- The blog references "upcoming language features" and "upcoming feature" flags for the new `nonisolated async` caller-context behavior but does not name the specific feature flag identifier in the captured text (SRC: src-11 §Migration to upcoming features). Likely needs another source (e.g. Swift Evolution proposal, release notes) to pin the exact flag name (e.g. NonisolatedNonsendingByDefault).
- The blog mentions the default-isolation option but the captured text does not enumerate the full set of values or how to enable it per-target beyond the `-default-isolation MainActor` flag shown in the code comment (SRC: src-11 §Single-threaded by default). Likely needs another source.
- "Safe Systems Programming" section introduces `InlineArray` and `Span`; relationship to concurrency/Sendable is not detailed in the captured text (SRC: src-11 §Safe Systems Programming). Likely needs another source.
