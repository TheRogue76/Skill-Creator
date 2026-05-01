---
id: src-26
url: https://developer.apple.com/videos/play/wwdc2025/270/
title: Code-along: Elevate an app with Swift concurrency
author: Apple — Sima
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "The `await` keyword marks a possible suspension point."
> (SRC: src-26 §08:01)

> "The await keyword indicates a point in your code where other work can happen while your function is suspended."
> (SRC: src-26 §08:43)

> "This is called a 'data race', which can lead to runtime bugs like crashes and unpredictable behavior."
> (SRC: src-26 §18:43)

- Approachable concurrency configuration: Xcode 26 enables main actor by default mode plus a few upcoming features by default in new app projects, providing a more approachable path to concurrency (SRC: src-26 §02:11).
- In approachable concurrency mode, the Swift 6 language mode provides data-race safety without introducing concurrency until you are ready (SRC: src-26 §02:32).
- To enable approachable concurrency in existing projects, consult the Swift migration guide (SRC: src-26 §02:43).
- `nonisolated` on a type is a feature introduced in Swift 6.1; when applied, all of the type's properties and methods are automatically nonisolated (SRC: src-26 §13:49).
- Applying `@concurrent` and `async` to a method tells Swift to always switch to a background thread when running it (SRC: src-26 §14:14).
- `async let` lets the concurrent thread pool schedule two independent tasks to start on two different background threads at once, taking advantage of multiple cores (SRC: src-26 §16:45).
- `TaskGroup` provides fine-grained control over child tasks and their results, allowing any number of child tasks to run in parallel (SRC: src-26 §27:56).
- `TaskGroup` conforms to `AsyncSequence`, so you can iterate over results as they finish, then `await` the whole group to finish remaining child tasks (SRC: src-26 §28:33).

## Behaviors and patterns

- The sample app starts single-threaded and gradually introduces async code only as needed; expensive work (sticker extraction, dominant color computation) is performed by a `PhotoProcessor` struct (SRC: src-26 §00:58).
- `PhotosPickerItem` conforms to `Transferable`, allowing `loadTransferable` (asynchronous) to load a requested representation such as `Data` (SRC: src-26 §05:20).
- Calling the async `loadTransferable` from a non-async function produces a compiler error; Xcode suggests marking the calling function `async`, then suggests adding `await` at the call site (SRC: src-26 §05:41).
- In SwiftUI, kick off async work when a view appears using the `task` modifier; combined with `LazyHStack`, photo-loading tasks only start for views that need to render, avoiding unnecessary work (SRC: src-26 §06:49).
- Suspension semantics: `loadPhoto` starts on the main thread, suspends at `await loadTransferable`, the Transferable framework runs `loadTransferable` on a background thread, and `loadPhoto` resumes on the main thread to update the image; the main thread remains free to handle UI events while suspended (SRC: src-26 §08:01).
- Adding synchronous expensive image processing on the main thread caused Severe Hangs (visible in Instruments) blocking for more than 10 seconds in the heaviest stack (SRC: src-26 §11:23).
- Because the app is in main actor by default mode, `PhotoProcessor` is implicitly tied to `@MainActor`, so all of its methods must run on the main actor unless changed (SRC: src-26 §13:18).
- Migration step to offload work: mark the whole `PhotoProcessor` type `nonisolated`, then mark `process` with `@concurrent` and `async` so it always runs on a background thread (SRC: src-26 §13:42).
- After making `process` `@concurrent async`, callers must `await` the call; Xcode suggests this fix automatically (SRC: src-26 §15:17).
- Moving work off the main thread fixed scroll hangs but the image still took a while to appear; responsiveness alone is not enough, results must also arrive quickly (SRC: src-26 §15:46).
- Sticker extraction and dominant color extraction are independent, so they can run in parallel using `async let`; multiline cursor (control-shift-down) was used to add `async` in front of the `sticker` and `colors` variables (SRC: src-26 §16:30).
- Running both extractions in parallel on the same shared `ColorExtractor` instance triggered a Swift 6 compile-time data-race error because `PhotoProcessor` was not safe to share between concurrent tasks (SRC: src-26 §17:45).
- `ColorExtractor` operates on low-level mutable image data including pixel buffers, so it is not safe to access concurrently; sharing one instance across parallel tasks would cause concurrent access to the same memory (SRC: src-26 §18:13).
- Swift 6 promotes what would have been runtime data-race bugs into compile-time errors; the error's "help" button links to more information on the Swift website (SRC: src-26 §18:51).
- Decision order for resolving a data race: (1) ask whether the mutable state needs to be shared at all — often you can avoid sharing it; (2) if it must be shared, extract what you need into a value type that is safe to send; (3) only if neither works, isolate the state to an actor such as `MainActor` (SRC: src-26 §19:17).
- Fix applied: move the `ColorExtractor` from a stored property on `PhotoProcessor` to a local variable inside `extractColors`, so each photo gets its own instance and nothing outside the function can access it (SRC: src-26 §20:00).
- Recap of optimization: `@concurrent` moved image processing off the main thread, and `async let` parallelized sticker and color extraction (SRC: src-26 §21:26).
- Performance guidance: optimizations with Swift concurrency should always be based on data from analysis tools such as the time profiler instrument; if you can make code more efficient without introducing concurrency, do that first (SRC: src-26 §21:50).
- A second data race occurred when a `visualEffect` closure tried to read main-actor-protected view state; SwiftUI offloads visual effect computation off the main thread for performance (SRC: src-26 §22:59).
- The `visualEffect` closure is `@Sendable` (visible in its definition), indicating it will be evaluated on a background thread (SRC: src-26 §23:53).
- Fix for the `visualEffect` race: since SwiftUI calls the closure again whenever `selection` changes, capture a copy of `selection` via the closure capture list so the closure operates on a copy and is data-race free (SRC: src-26 §24:06).
- Two scenarios contrasted: in the `async let` case the developer introduced the race themselves by running code in parallel; in the `visualEffect` case a SwiftUI API offloaded work to the background on the developer's behalf (SRC: src-26 §24:58).
- `Data` is a `Sendable` value type and implements copy-on-write, so passing it to parallel `extractSticker` and `extractColors` causes no data race (SRC: src-26 §25:25).
- Main actor by default mode isolates classes (such as the view model) to `MainActor`, so they are safe to reference from concurrent code; the code switches to the main actor to access state (SRC: src-26 §26:09).
- For an unbounded number of parallel tasks (one per unprocessed photo), use `TaskGroup` rather than `async let`, which is suited to a fixed known number of tasks (SRC: src-26 §27:37).
- TaskGroup adoption pattern: declare the group, iterate over selections, skip already-processed photos, add a child task that loads data and processes the photo, then iterate the group as an async sequence to store each result into `processedPhotos` (SRC: src-26 §28:51).
- After all photos are processed, set the `finishedLoading` state property, then add a `ShareLink` in the toolbar populated with a sticker per selected photo to enable export (SRC: src-26 §30:03).

## Code examples

```swift
// From src-26 §05:20 — loading data from a PhotosPickerItem (initial)
func loadPhoto(_ selectedPhoto: SelectedPhoto) {
    let data = selectedPhoto.item.loadTransferable(type: Data.self)
    // ...
}
```

```swift
// From src-26 §06:01 — after applying Xcode fixes: async + await
func loadPhoto(_ selectedPhoto: SelectedPhoto) async {
    let data = await selectedPhoto.item.loadTransferable(type: Data.self)
    // ...
}
```

```swift
// From src-26 §06:43 — calling async work from SwiftUI view
StickerPlaceholder()
    .task {
        await viewModel.loadPhoto(selectedPhoto)
    }
```

```swift
// From src-26 §13:42 — decoupling PhotoProcessor from MainActor
nonisolated struct PhotoProcessor {
    let colorExtractor = ColorExtractor()

    @concurrent
    func process(data: Data) async -> ProcessedPhoto {
        let sticker = extractSticker(data)
        let colors = extractColors(data)
        return ProcessedPhoto(sticker: sticker, colors: colors)
    }
}
```

```swift
// From src-26 §15:17 — awaiting the @concurrent async process
let processed = await photoProcessor.process(data: data)
```

```swift
// From src-26 §17:09 — parallelizing with async let
@concurrent
func process(data: Data) async -> ProcessedPhoto {
    async let sticker = extractSticker(data)
    async let colors = extractColors(data)
    return await ProcessedPhoto(sticker: sticker, colors: colors)
}
```

```swift
// From src-26 §20:45 — fixing the data race by moving ColorExtractor local
nonisolated struct PhotoProcessor {
    func extractColors(_ data: Data) -> [Color] {
        let colorExtractor = ColorExtractor()
        return colorExtractor.extract(from: data)
    }
}
```

```swift
// From src-26 §24:06 — capturing selection in a @Sendable visualEffect closure
.visualEffect { [selection = viewModel.selection] content, proxy in
    content
        .offset(/* ... */)
        .blur(/* ... */)
        .opacity(/* ... */)
}
```

```swift
// From src-26 §28:51 — TaskGroup for processing all photos in parallel
func processAllPhotos() async {
    await withTaskGroup(of: (SelectedPhoto.ID, ProcessedPhoto).self) { group in
        for selected in selection {
            if processedPhotos[selected.id] != nil { continue }
            group.addTask {
                let data = try? await selected.item.loadTransferable(type: Data.self)
                let processed = await photoProcessor.process(data: data!)
                return (selected.id, processed)
            }
        }
        for await (id, processed) in group {
            processedPhotos[id] = processed
        }
    }
}
```

## Caveats and pitfalls

- "Now, that we’ve added the image processing code, which is running on the main thread, and takes a long time to complete, the main thread is unable to receive any UI updates, like responding to scrolling gestures, leading to poor user experience in my app."
  (SRC: src-26 §12:09)
- "If we move work off the main thread but it takes a long time to get results to the user, that can still lead to a frustrating experience using the app."
  (SRC: src-26 §15:59)
- "The optimizations you make with Swift concurrency should always be based on data from analysis tools, such as the time profiler instrument. If you can make your code more efficient without introducing concurrency, you should always do that first."
  (SRC: src-26 §21:50)
- Decision hierarchy for shared mutable state — prefer not sharing; otherwise use a Sendable value type; only as a last resort isolate to an actor like `MainActor` (SRC: src-26 §19:17).

## Related claims worth verifying

- "Analyze hangs with Instruments" session referenced for diagnosing main-thread hangs (SRC: src-26 §11:44). Likely needs another source.
- "Explore concurrency in SwiftUI" session referenced for SwiftUI's offloading of `visualEffect` to background (SRC: src-26 §23:29). Likely needs another source.
- "Beyond the basics of structured concurrency" session referenced for advanced TaskGroup capabilities including ordering (SRC: src-26 §31:23). Likely needs another source.
- "Embracing Swift concurrency" session referenced for deeper coverage of Swift's concurrency model (SRC: src-26 §32:24). Likely needs another source.
- The Swift Migration Guide is referenced for migrating existing projects to approachable concurrency features (SRC: src-26 §32:33). Likely needs another source.
