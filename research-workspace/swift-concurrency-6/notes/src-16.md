---
id: src-16
url: https://developer.apple.com/videos/play/wwdc2021/10132/
title: Meet async/await in Swift
author: null
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Asynchronous programming is a regular activity for many of you. So you know it's all too easy to write asynchronous code that's verbose, complex, and even incorrect. Async/await in Swift can help out. Using it, you can write asynchronous code just as easily as you write regular code."
> (SRC: src-16 §00:18)

> "When you mark a function async, the keyword should go just before 'throws' in the function signature, like this, or before the arrow if the function doesn't throw."
> (SRC: src-16 §08:40)

> "Just like 'try' is needed to call functions that are marked 'throws,' 'await' is needed to call functions that are marked 'async.'"
> (SRC: src-16 §09:59)

> "If an expression has multiple async function calls in it, you only need to write 'await' once, just like you only need one 'try' for an expression with multiple throwing function calls."
> (SRC: src-16 §10:06)

> "When dealing with an async expression that throws, you'll need to put try before await, like this."
> (SRC: src-16 §10:22)

> "An async sequence is just like a normal sequence except that it vends its elements asynchronously. So fetching the next item must be marked with the await keyword, indicating that it's async."
> (SRC: src-16 §14:20)

> "The keyword indicates that your async function might suspend there."
> (SRC: src-16 §15:06)

> "Like a normal function, when it's done, it will finish and return control to your function. But unlike a normal function, it can give up control of the thread in an entirely different way: by suspending."
> (SRC: src-16 §16:09)

> "Suspending is the function's way of telling the system, 'I know you have a lot of work to do. You decide what's most important.'"
> (SRC: src-16 §16:46)

> "While an async function may suspend, just because it's marked async doesn't necessarily mean that it will suspend. And by the same token, just because you see an 'await' doesn't mean the function will definitely suspend there."
> (SRC: src-16 §17:33)

> "An async task packages up the work in the closure and sends it to the system for immediate execution on the next available thread, like the async function on a global dispatch queue."
> (SRC: src-16 §23:09)

> "This pattern comes up all the time, and it has a name: a continuation."
> (SRC: src-16 §28:53)

- Synchronous functions block the calling thread until they finish; while a sync function runs, the thread can't do anything else (SRC: src-16 §00:59).
- Asynchronous functions unblock the thread quickly after kicking off their work, allowing the thread to do other things while long-running work completes (SRC: src-16 §01:50).
- SDK async functions notify completion in different ways: completion handlers, delegate callbacks, or by being marked `async` and returning a value (SRC: src-16 §01:35).
- Properties and initializers can also be async, not just functions (SRC: src-16 §13:01).
- To mark a property `async`, an explicit getter is required (SRC: src-16 §13:38).
- As of Swift 5.5, property getters can also throw; if a property is both async and throws, `async` goes right before `throws` (SRC: src-16 §13:44).
- Only read-only properties can be async (no setters) (SRC: src-16 §13:58).
- `await` can be used in for loops to iterate over async sequences (SRC: src-16 §14:13).
- A continuation is the bridge from completion-handler-style APIs to async functions; the caller awaits the result and the closure resumes the suspended caller when work completes (SRC: src-16 §28:59).
- `withCheckedThrowingContinuation` lifts completion blocks with errors up to throwing async Swift functions; `withCheckedContinuation` is its non-throwing counterpart (SRC: src-16 §29:47).

## Behaviors and patterns

- Marking a function `async` allows its signature to be simpler: a successful value is returned directly and an error is just thrown, replacing completion-handler plumbing (SRC: src-16 §08:50).
- After calling an awaitable function like URLSession's `data(for:)`, the function suspends quickly, unblocking the thread to do other work (SRC: src-16 §09:29).
- When an awaitable function throws, the entire awaited expression is marked `try await` (SRC: src-16 §10:18).
- When an awaited async function eventually finishes, its returned values or thrown error flow back into the calling function and execution continues where it left off (SRC: src-16 §10:25).
- Swift's async functions guarantee the caller is notified — the function must either return or throw — so silent failures (a forgotten completion handler call) are impossible (SRC: src-16 §11:54).
- A normal function can only give up control of a thread by finishing, and only to its caller (SRC: src-16 §15:55).
- When an async function suspends, it gives control of the thread to the system rather than back to its caller; the system is then free to use the thread for other work (SRC: src-16 §16:31).
- The system later resumes the suspended async function when it decides that work is most important; an async function may suspend and resume any number of times, or not at all (SRC: src-16 §17:01).
- Other work scheduled later (e.g. a user tap) can run before previously queued async work because the system, not the function, decides scheduling order while suspended (SRC: src-16 §18:38).
- An async function may resume onto an entirely different thread than the one it suspended on (SRC: src-16 §19:49).
- When a function suspends itself, its callers are also suspended, so the callers must be `async` as well (SRC: src-16 §20:08).
- XCTest supports `async` test functions out of the box: add `async` to the test, drop the expectation/fulfill/wait dance, and `await` the API directly (SRC: src-16 §21:20).
- You cannot call async functions in non-async contexts; for example, SwiftUI's `onAppear` takes a non-async closure (SRC: src-16 §22:44).
- The async `Task` API bridges sync to async contexts by packaging work in a closure and sending it to the system for immediate execution on the next available thread (SRC: src-16 §23:05).
- As of Swift 5.5, the Swift compiler automatically generates async alternatives for completion-handler APIs imported from Objective-C (SRC: src-16 §24:57).
- The compiler also generates async alternatives for delegate methods that pass a completion handler to you (SRC: src-16 §25:10).
- Naming guidance: async functions should omit leading words like "get" because the result is returned directly rather than via a callback (SRC: src-16 §25:56).
- Pattern for writing your own async alternative: wrap a completion-handler-based call inside `withCheckedThrowingContinuation` and call `continuation.resume(...)` with the result inside the completion handler (SRC: src-16 §29:47).
- For event-driven/delegate APIs, the continuation can be stored as state, used to resume later, then nilled out so it isn't called more than once (SRC: src-16 §31:55).

## Code examples

```swift
// From src-16 §08:30 — async/throws function signature and body
func fetchThumbnail(for id: String) async throws -> UIImage {
    let request = thumbnailURLRequest(for: id)
    let (data, _) = try await URLSession.shared.data(for: request)
    let maybeImage = UIImage(data: data)
    guard let thumbnail = await maybeImage?.thumbnail else {
        throw ThumbnailFailedError()
    }
    return thumbnail
}
```

```swift
// From src-16 §13:16 — async, throwing, read-only property on UIImage
extension UIImage {
    var thumbnail: UIImage? {
        get async throws {
            let size = CGSize(width: 40, height: 40)
            return await self.byPreparingThumbnail(ofSize: size)
        }
    }
}
```

```swift
// From src-16 §14:13 — for-await-in over an async sequence
for await id in staticImageIDsURL.lines {
    let thumbnail = await fetchThumbnail(for: id)
    collage.add(thumbnail)
}
```

```swift
// From src-16 §22:55 — bridging sync onAppear to async via Task
.onAppear {
    Task {
        self.image = try? await self.viewModel.fetchThumbnail(for: post.id)
    }
}
```

```swift
// From src-16 §29:47 — withCheckedThrowingContinuation bridge
func persistentPosts() async throws -> [Post] {
    typealias PostContinuation = CheckedContinuation<[Post], Error>
    return try await withCheckedThrowingContinuation { (continuation: PostContinuation) in
        self.getPersistentPosts { posts, error in
            if let error = error {
                continuation.resume(throwing: error)
            } else {
                continuation.resume(returning: posts)
            }
        }
    }
}
```

```swift
// From src-16 §31:55 — storing a continuation for delegate-style APIs
func sharedPostsFromPeer() async throws -> [Post] {
    try await withCheckedThrowingContinuation { continuation in
        self.activeContinuation = continuation
        self.peerManager.syncSharedPosts()
    }
}

// later, in a delegate callback:
self.activeContinuation?.resume(returning: posts)
self.activeContinuation = nil
```

## Caveats and pitfalls

- "To Swift, a completion handler like fetchThumbnails is just a closure. While we want to be sure that it's always invoked, in Swift there's no way to enforce that it is." (SRC: src-16 §06:57)
- Forgetting to invoke the completion handler on every path (e.g. after `guard else return`) leaves callers unnotified; in the example, the row "will just show a spinner forever" (SRC: src-16 §06:01).
- "You need to be aware that the state of your app can change dramatically when your function suspends." (SRC: src-16 §19:19)
- "The function may suspend, and other things may happen while it's suspended between the lines of the function. More than that, the function may resume onto an entirely different thread." (SRC: src-16 §19:42)
- "Continuations have a simple but important contract. Resume must be called exactly once on every path." (SRC: src-16 §30:56)
- "If the continuation is discarded without resume being called, the Swift runtime will log a warning since this will result in async calls never unsuspending." (SRC: src-16 §31:08)
- "If a continuation is resumed multiple times in the same function, however, this is a more serious error as it can corrupt program data. To combat this, the Swift runtime will detect attempts to call resume multiple times and will ensure a fatal error occurs at the second resumption point." (SRC: src-16 §31:18)
- For delegate APIs that may be called many times or not at all, it is critical to resume any active continuations exactly once (SRC: src-16 §32:37).

## Related claims worth verifying

- Mentions "Meet AsyncSequence" session for more on async sequences (SRC: src-16 §14:50). Likely needs another source.
- Mentions "Explore structured concurrency in Swift" for running many async tasks in parallel (SRC: src-16 §14:55). Likely needs another source.
- Mentions "Protect mutable state with Swift actors" session for issues raised by suspension (e.g. resuming on a different thread) (SRC: src-16 §19:54). Likely needs another source.
- Mentions "Discover concurrency in SwiftUI" for SwiftUI integration (SRC: src-16 §23:45). Likely needs another source.
- Mentions "Swift concurrency: Behind the scenes" for lower-level details including continuations (SRC: src-16 §32:49). Likely needs another source.
