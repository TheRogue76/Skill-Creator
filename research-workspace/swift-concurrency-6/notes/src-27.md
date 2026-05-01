---
id: src-27
url: https://developer.apple.com/videos/play/wwdc2025/266/
title: Explore concurrency in SwiftUI
author: Apple — Daniel (SwiftUI team)
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Swift 6.2 introduces a new language mode, which marks all types in a module with the @MainActor annotation implicitly."
> (SRC: src-27 §01:12)

> "In SwiftUI, View is isolated on the @MainActor"
> (SRC: src-27 §03:17)

> "SwiftUI’s concurrency annotations express its runtime semantics."
> (SRC: src-27 §06:58)

> "In Swift, awaiting on an async function creates a suspension point."
> (SRC: src-27 §20:15)

- Swift uses data isolation to understand and verify the safety of all mutable states (SRC: src-27 §02:57).
- A "dotted line" in the talk's diagrams indicates inferred isolation — the annotation is implied at compile time but not actually written in the code (SRC: src-27 §03:31).
- When a type is isolated on the @MainActor, all of its members are implicitly isolated as well (SRC: src-27 §03:42).
- @MainActor is SwiftUI’s compile-time default (SRC: src-27 §04:28).
- "Sending" a variable in Swift means crossing the boundary from one isolation domain (e.g. main actor) into a nonisolated/background region; this requires the type to be Sendable (SRC: src-27 §13:10).

## Behaviors and patterns

- A struct conforming to SwiftUI's `View` protocol becomes @MainActor isolated because `View` declares @MainActor isolation (SRC: src-27 §02:50).
- Because the view type is @MainActor isolated, the `body` property and other members like `@State` variables are implicitly @MainActor isolated as well (SRC: src-27 §03:51).
- Inside `body`, accessing other member properties (e.g. `model.scheme`, bindings to model properties) is allowed because shared @MainActor isolation guarantees the accesses are safe (SRC: src-27 §04:04).
- Data model types do not need @MainActor annotations; if instantiated inside the view's declaration, Swift ensures the model instance is properly isolated (SRC: src-27 §05:03).
- A `Task { ... }` started inside an @MainActor-isolated view body inherits main-actor isolation, so its closure runs on the main thread (SRC: src-27 §05:24).
- Use a `Task` to switch from synchronous SwiftUI callbacks into an async context to call async functions (SRC: src-27 §05:24).
- AppKit and UIKit APIs are exclusively @MainActor isolated; SwiftUI interoperates with these frameworks, which is one practical reason `View` is @MainActor (SRC: src-27 §05:55).
- `UIViewRepresentable` refines `View`, so a conforming type is also @MainActor isolated; `makeUIView` therefore needs no @MainActor annotation to call @MainActor-isolated APIs like `UILabel()` (SRC: src-27 §06:05).
- SwiftUI annotates its APIs with @MainActor because that reflects the framework's intended runtime semantics (SRC: src-27 §06:42).
- SwiftUI offloads built-in animations' intermediary-state calculations to a background thread to keep the main thread free (SRC: src-27 §08:10).
- Because a SwiftUI `View` struct is not an object with a fixed memory location, SwiftUI creates a separate runtime representation that enables optimizations such as evaluating parts of the view on a background thread (SRC: src-27 §09:26).
- SwiftUI reserves background-thread evaluation for cases where it does a lot of compute on your behalf, especially high-frequency geometry calculations (SRC: src-27 §09:56).
- `Shape.path(in:)` may be called from a background thread while the shape is animating (SRC: src-27 §10:14).
- The closure passed to the `visualEffect` view modifier may be called from a background thread because visual effects can be expensive to render (SRC: src-27 §10:46).
- The `Layout` protocol may call its requirement methods off the main thread (SRC: src-27 §11:31).
- The first argument (closure) of `onGeometryChange` may be called from a background thread (SRC: src-27 §11:36).
- SwiftUI expresses these background-thread runtime semantics via the `Sendable` annotation on the relevant closures (SRC: src-27 §11:54).
- The `Sendable` keyword serves as a reminder of potential data-race conditions when sharing data from the @MainActor (SRC: src-27 §12:20).
- When a SwiftUI API requires a sendable function, the framework typically provides the variables you need as function arguments so you don't need to touch external state (SRC: src-27 §12:58).
- A `View` value is considered Sendable by the compiler because it is protected by @MainActor; therefore `self` can be sent into a sendable closure, but its @MainActor-isolated stored properties cannot be read from the nonisolated region (SRC: src-27 §15:08).
- Pattern to fix the "@MainActor property in a sendable closure" error: copy the needed value into the closure's capture list (e.g. capture a `Bool` like `pulse`) so you send a sendable copy instead of `self` (SRC: src-27 §15:52).
- Alternative strategy for sharing state with a sendable closure: make everything being read `nonisolated` (SRC: src-27 §16:42).
- Most SwiftUI APIs (e.g. `Button`'s action callback) are synchronous; you switch to an async context with a `Task` to call concurrent code (SRC: src-27 §17:07).
- Synchronous action closures are designed for setting up time-sensitive UI updates (e.g. triggering loading-state animations with `withAnimation`) before kicking off a long-running async task (SRC: src-27 §17:29).
- `withAnimation` is used in synchronous callbacks to trigger loading-state changes synchronously; once the async work completes, another synchronous state mutation reverses the loading state (SRC: src-27 §18:00).
- For a continuous gesture like scrolling (`onScrollVisibilityChange`), whether a state mutation lands on the same frame as the gesture callback materially affects the visual result (SRC: src-27 §19:53).
- Awaiting causes the compiler to split an async function at each `await`; the runtime can pause for an arbitrary amount of time before resuming the second half (SRC: src-27 §20:22).
- Suspension can push a state mutation past the device's refresh deadline, causing the animation to look laggy and out of step — so a mutation inside an async function may not achieve the intended visual effect (SRC: src-27 §21:02).
- SwiftUI provides synchronous callbacks by default to avoid unintentional suspension of async code; updating UI in synchronous closures is easy to do correctly, and you can opt into async via `Task` (SRC: src-27 §21:26).
- Synchronous mutations of observable properties and synchronous callbacks are the most natural interactions with SwiftUI; a great UX does not require a lot of custom concurrent logic (SRC: src-27 §21:54).
- Recommended architecture for apps with significant concurrent work: separate async/non-UI logic from view logic, using a piece of state as a bridge — the state initiates async tasks and async results synchronously mutate state to drive UI updates (SRC: src-27 §22:15).
- Keep the async context inside a view's `Task` simple — it should mainly inform the model about a UI event (SRC: src-27 §23:08).
- Separating UI code from long-running async logic makes it easier to write tests for async code, and tests can avoid importing SwiftUI (SRC: src-27 §22:53).
- With Swift 6.2's default actor isolation, existing apps can typically delete most explicit @MainActor annotations (SRC: src-27 §23:48).
- `Mutex` is recommended as an important tool for making a class Sendable (SRC: src-27 §24:01).

## Code examples

```swift
// From src-27 §02:50
// ColorExtractorView conforms to View, which is @MainActor-isolated.
// The dotted-line @MainActor on the struct is inferred (not written).
struct ColorExtractorView: View {
    @State private var model = ExtractorModel()
    var body: some View {
        // Accessing model.scheme and $model.colorCount is allowed
        // because all members share @MainActor isolation.
        ...
    }
}
```

```swift
// From src-27 §05:24
// A Task started inside a @MainActor view body inherits main-actor
// isolation, so the async call runs on the main thread.
SchemeContentView(...)
    .onTapGesture {
        Task {
            await extractColors()
        }
    }
```

```swift
// From src-27 §06:05
// UIViewRepresentable refines View, so it is @MainActor-isolated.
// makeUIView can call @MainActor-only APIs (UILabel.init) without
// any extra annotation.
struct MyLabel: UIViewRepresentable {
    func makeUIView(context: Context) -> UILabel {
        UILabel()
    }
    ...
}
```

```swift
// From src-27 §15:52
// Fix for "cannot reference @MainActor property in sendable closure":
// capture the value type (Bool) in the closure's capture list so we
// send a sendable copy instead of `self`.
Text("...")
    .visualEffect { [pulse] content, _ in
        content.blur(radius: pulse ? 5 : 0)
    }
```

```swift
// From src-27 §22:15
// Pattern: state bridges UI and async work.
// 1. Synchronous tap kicks off a Task.
// 2. The Task awaits async work in the model.
// 3. When done, it performs a synchronous state mutation that
//    drives UI updates.
.onTapGesture {
    Task {
        let result = await model.extract()
        isLoading = false   // synchronous mutation drives UI
    }
}
```

## Caveats and pitfalls

- "Sometimes, SwiftUI runs your code off the main thread."
  (SRC: src-27 §09:18)
- "The best strategy to avoid data-race conditions, is to not share data between concurrent tasks at all."
  (SRC: src-27 §12:50)
- Sending `self` (a View) into a sendable closure compiles because View is Sendable under @MainActor protection, but reading its @MainActor-isolated stored properties from the nonisolated region is unsafe and rejected by the compiler (SRC: src-27 §15:18).
- "A mutation in an async function may not help achieving your goal" because suspension can delay it past the device's refresh deadline, producing laggy animations (SRC: src-27 §21:20).
- Async functions require extra consideration when working with animations; prefer synchronous action closures for time-sensitive UI updates (SRC: src-27 §18:22).

## Related claims worth verifying

- Session "Embracing Swift Concurrency" referenced as a primer for Swift Concurrency concepts (SRC: src-27 §03:09). Likely needs another source.
- Session "Elevate an app with Swift Concurrency" referenced for practical performance techniques using tasks and structured concurrency (SRC: src-27 §07:49). Likely needs another source.
- `Mutex` is mentioned as a tool for making a class Sendable but its API is not detailed; "Check out its official documentation" (SRC: src-27 §24:01). Likely needs another source.
- Swift 6.2's "new language mode" that implicitly marks all module types @MainActor is mentioned but not fully specified (SRC: src-27 §01:12). Likely needs another source.
