---
id: src-51
url: https://www.swiftbysundell.com/articles/connecting-async-await-with-other-swift-code/
title: Connecting async/await to other Swift code
author: John Sundell
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "async/await enables us to annotate asynchronous functions (or computed properties) with the `async` keyword, which in turn requires us to use the `await` keyword when calling them."
> (SRC: src-51 §What's async/await?)

> "the system will automatically manage all of the complexity that's involved in waiting for such an asynchronous call to complete, without blocking any other, outside code from executing."
> (SRC: src-51 §What's async/await?)

- The article was published 21 Jun 2021 and is tagged `concurrency` and `Swift 5.5`; it has been archived as outdated (SRC: src-51 §Header).
- async/await is positioned as likely to become the primary way to write asynchronous code on Apple's platforms going forward (SRC: src-51 §Intro).

## Behaviors and patterns

- An `async`-marked function may call other async functions by prefixing them with `await`; local execution is suspended until the nested `await` completes, without blocking other code (SRC: src-51 §What's async/await?).
- To call an `async`-marked function from a synchronous context (e.g. a UIKit view controller), wrap the call in a `Task { ... }` block (SRC: src-51 §Calling async functions from a synchronous context).
- Inside a `Task`, Swift's standard `do/try/catch` mechanism can be used for error handling of asynchronous calls (SRC: src-51 §Calling async functions from a synchronous context).
- The Task-based pattern removes the need for the "weak self-dance" to avoid retain cycles, and UI updates are automatically dispatched on the main queue by the main actor (SRC: src-51 §Calling async functions from a synchronous context).
- Existing completion-handler-based APIs do not need significant API changes to support async/await; they can be wrapped with `withCheckedThrowingContinuation` inside an `async`-marked overload (SRC: src-51 §Retrofitting existing APIs with async/await support).
- Inside the continuation closure, call the legacy completion-handler API and resume the continuation with the resulting `Result` via `continuation.resume(with: result)` (SRC: src-51 §Retrofitting existing APIs with async/await support).
- Once wrapped, the new `async throws` overload can be awaited like any system-provided async API, including in nested `await` chains within other async functions (SRC: src-51 §Retrofitting existing APIs with async/await support).
- For Combine pipelines that emit a single output, a `singleOutput()` async extension on `Publisher` can be implemented using `withCheckedThrowingContinuation` and `sink` (SRC: src-51 §Adapting single-output Combine publishers).
- The continuation-based `singleOutput` retains the `AnyCancellable` via closure capture until the operation completes; on the first received value it sets a `didReceiveValue` flag, cancels the subscription, and resumes the continuation with the value (SRC: src-51 §Adapting single-output Combine publishers).
- On `.failure`, the continuation is resumed by throwing the error; on `.finished` without a value, it throws a custom `Publishers.MissingOutputError` (SRC: src-51 §Adapting single-output Combine publishers).
- On iOS 15 / macOS Monterey (and other Apple 2021 OS releases) or later, `Publisher.values` exposes the publisher as an async sequence, allowing a simpler `singleOutput` that uses `for try await output in values { return output }` (SRC: src-51 §Adapting single-output Combine publishers).
- Returning from inside the `for try await` loop on the first value implicitly cancels the subscription to the publisher (SRC: src-51 §Adapting single-output Combine publishers).
- The article notes that Swift's concurrency system also includes "more 'Combine-like' ways to emit dynamic streams of values over time (such as async sequences and streams)" beyond single-output adaptation (SRC: src-51 §Adapting single-output Combine publishers).

## Code examples

```swift
// From src-51 §What's async/await?
struct DocumentLoader {
    var urlSession = URLSession.shared
    var decoder = JSONDecoder()

    func loadDocument(withID id: Document.ID) async throws -> Document {
        let url = urlForForLoadingDocument(withID: id)
        let (data, _) = try await urlSession.data(from: url)
        return try decoder.decode(Document.self, from: data)
    }

    ...
}
```

```swift
// From src-51 §Calling async functions from a synchronous context
class DocumentViewController: UIViewController {
    private let documentID: Document.ID
    private let loader: DocumentLoader

    ...

    private func loadDocument() {
        Task {
            do {
                let document = try await loader.loadDocument(withID: documentID)
                display(document)
            } catch {
                display(error)
            }
        }
    }

    private func display(_ document: Document) {
        ...
    }

    private func display(_ error: Error) {
        ...
    }
}
```

```swift
// From src-51 §Retrofitting existing APIs with async/await support
struct CommentLoader {
    ...

    func loadCommentsForDocument(
        withID id: Document.ID,
        then handler: @escaping (Result<[Comment], Error>) -> Void
    ) {
        ...
    }
}
```

```swift
// From src-51 §Retrofitting existing APIs with async/await support
extension CommentLoader {
    func loadCommentsForDocument(
        withID id: Document.ID
    ) async throws -> [Comment] {
        try await withCheckedThrowingContinuation { continuation in
            loadCommentsForDocument(withID: id) { result in
                continuation.resume(with: result)
            }
        }
    }
}
```

```swift
// From src-51 §Retrofitting existing APIs with async/await support
struct DocumentLoader {
    var commentLoader: CommentLoader
    var urlSession = URLSession.shared
    var decoder = JSONDecoder()

    func loadDocument(withID id: Document.ID) async throws -> Document {
        let url = urlForForLoadingDocument(withID: id)
        let (data, _) = try await urlSession.data(from: url)
        var document = try decoder.decode(Document.self, from: data)
        document.comments = try await commentLoader.loadCommentsForDocument(
            withID: id
        )
        return document
    }
}
```

```swift
// From src-51 §Adapting single-output Combine publishers
extension Publishers {
    struct MissingOutputError: Error {}
}

extension Publisher {
    func singleOutput() async throws -> Output {
        var cancellable: AnyCancellable?
        var didReceiveValue = false

        return try await withCheckedThrowingContinuation { continuation in
            cancellable = sink(
                receiveCompletion: { completion in
                    switch completion {
                    case .failure(let error):
                        continuation.resume(throwing: error)
                    case .finished:
                        if !didReceiveValue {
                            continuation.resume(
                                throwing: Publishers.MissingOutputError()
                            )
                        }
                    }
                },
                receiveValue: { value in
                    guard !didReceiveValue else { return }

                    didReceiveValue = true
                    cancellable?.cancel()
                    continuation.resume(returning: value)
                }
            )
        }
    }
}
```

```swift
// From src-51 §Adapting single-output Combine publishers
extension Publisher {
    func singleOutput() async throws -> Output {
        for try await output in values {
            // Since we're immediately returning upon receiving
            // the first output value, that'll cancel our
            // subscription to the current publisher:
            return output
        }

        throw Publishers.MissingOutputError()
    }
}
```

```swift
// From src-51 §Adapting single-output Combine publishers
struct CommentLoader {
    ...

    func loadCommentsForDocument(
        withID id: Document.ID
    ) -> AnyPublisher<[Comment], Error> {
        ...
    }
}

...

let comments = try await loader
    .loadCommentsForDocument(withID: documentID)
    .singleOutput()
```

## Caveats and pitfalls

- "the `continuation` that's passed into our wrapping closure can only be called once. If we accidentally call it twice, that'll result in a fatal error."
  (SRC: src-51 §Retrofitting existing APIs with async/await support)
- "our new `singleOutput` method will only return the first output value that a given Combine publisher emitted, so it should only be used on publishers which aren't expected to produce multiple values over time (unless we're only interested in the very first value)."
  (SRC: src-51 §Adapting single-output Combine publishers)
- "This article has been archived, as it was published several years ago, so some of its information might now be outdated."
  (SRC: src-51 §Header)
- async/await "is not backward compatible with older operating system versions" so bridging code that doesn't use it is important for many teams (SRC: src-51 §Conclusion).

## Related claims worth verifying

- The article references `AsyncStream`-like capabilities only as "async sequences and streams" without defining `AsyncStream` itself (SRC: src-51 §Adapting single-output Combine publishers). Likely needs another source for `AsyncStream` specifics.
- The article mentions that UI updates are dispatched on the main queue "by the main actor" but does not explain `@MainActor` semantics in depth (SRC: src-51 §Calling async functions from a synchronous context). Likely needs another source.
- The article links to a related WWDC article by "Vincent" about continuations for further detail on the call-once contract; that content is not summarized here (SRC: src-51 §Retrofitting existing APIs with async/await support). Likely needs another source.
- Distinction between `withCheckedContinuation` and `withCheckedThrowingContinuation` (the article uses only the throwing variant) is not discussed (SRC: src-51 §Retrofitting existing APIs with async/await support). Likely needs another source.
