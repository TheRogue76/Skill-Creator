---
id: src-44
url: https://www.hackingwithswift.com/articles/269/whats-new-in-swift-6
title: What's new in Swift 6.0?
author: Paul Hudson
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "complete concurrency checking is enabled by default"
> (SRC: src-44 §Complete concurrency enabled by default)

> "A `Sendable` type is one that can be safely passed around in a concurrent environment, which can include value types such as structs, final classes with constant properties, actors that automatically protect their own mutable state, and more."
> (SRC: src-44 §Complete concurrency enabled by default)

- SE-0414 defines isolation regions that allow the compiler to conclusively prove different parts of code can run concurrently (SRC: src-44 §Complete concurrency enabled by default).
- SE-0430 adds a new `sending` keyword for when values need to be sent between isolation regions (SRC: src-44 §Complete concurrency enabled by default).
- SE-0423 improves concurrency support when needing to operate with Objective-C frameworks (SRC: src-44 §Complete concurrency enabled by default).
- SE-0420 allows creating `async` functions that are isolated to the same actor as their caller (SRC: src-44 §Complete concurrency enabled by default).
- SE-0401 removes actor inference for property wrappers, a feature originally introduced in Swift 5.5 (SRC: src-44 §Complete concurrency enabled by default).
- SE-0412 requires global variables to be safe in concurrent environments (SRC: src-44 §Complete concurrency enabled by default).
- SE-0411 changes function default values to have the same isolation as the function they are inside (SRC: src-44 §Complete concurrency enabled by default).

## Behaviors and patterns

- Swift 6 improves concurrency checking and the Swift team say it "removes many false-positive data-race warnings" that were present in 5.10 (SRC: src-44 §Complete concurrency enabled by default).
- Before Swift 6, passing a non-sendable value from one actor to another produced concurrency checking warnings; SwiftUI view bodies run on the main actor but views themselves do not, which caused false-positive warnings (SRC: src-44 §Complete concurrency enabled by default).
- After SE-0414, Swift detects when a non-sendable value (e.g. `User`) isn't accessed from two or more places at once and suppresses the warning by analyzing program flow (SRC: src-44 §Complete concurrency enabled by default).
- Sendable objects in Swift 6 are effectively either those conforming to `Sendable` or those the compiler can prove are being used safely without conforming (SRC: src-44 §Complete concurrency enabled by default).
- Under SE-0401, structs/classes that use a property wrapper whose wrapped value is `@MainActor` no longer automatically become `@MainActor`; in Swift 6 a SwiftUI view using `@StateObject` of a `@MainActor` view model must itself be explicitly annotated `@MainActor` (SRC: src-44 §Complete concurrency enabled by default).
- Under SE-0412, both loose global variables and static variables stored in types are considered unsafe because they can be accessed anywhere at any time (SRC: src-44 §Complete concurrency enabled by default).
- To make a global/static safe under SE-0412, convert it to a sendable constant, restrict it to a global actor (e.g. `@MainActor`), or mark it `nonisolated(unsafe)` if you have no other option and know it's protected (SRC: src-44 §Complete concurrency enabled by default).
- Under SE-0411, a default parameter value that constructs a type can inherit the function's actor isolation; e.g. a `@MainActor` `init(logger: Logger = Logger())` is now allowed when both `DataController` and `Logger` are `@MainActor` (SRC: src-44 §Complete concurrency enabled by default).
- Concurrency warnings/errors that surface in Swift 6 reflect problems that "were there beforehand too — they just weren't being diagnosed automatically" (SRC: src-44 §Complete concurrency enabled by default).
- Swift 6 became "something of a dumping ground for code-breaking features"; some evolution proposals landed in earlier Swift versions but were disabled until Swift 6 language mode is enabled (SRC: src-44 §Where next?).
- Features now turned on under Swift 6 language mode include: bare slash regexes, access control for imports, concise magic file names, forward scan matching for trailing closures, `any` being required for existential types, importing forward-declared Objective-C interfaces and protocols, and deprecation of `@UIApplicationMain`/`@NSApplicationMain` (SRC: src-44 §Where next?).
- Moving from Swift 5.10 to Swift 6 without first trying compiler flags or strict concurrency checking has "a good chance your project won't build" (SRC: src-44 §Where next?).
- SE-0435 (mentioned as possibly landing in Swift 6) would allow developers to control the Swift language setting on individual targets to ease incremental migration (SRC: src-44 §Where next?).

## Code examples

```swift
// From src-44 §Complete concurrency enabled by default
class User {
    var name = "Anonymous"
}

struct ContentView: View {
    var body: some View {
        Text("Hello, world!")
            .task {
                let user = User()
                await loadData(for: user)
            }
    }

    func loadData(for user: User) async {
        print("Loading data for \(user.name)…")
    }
}
```

```swift
// From src-44 §Complete concurrency enabled by default
@MainActor
class ViewModel: ObservableObject {
    func authenticate() {
        print("Authenticating…")
    }
}
```

```swift
// From src-44 §Complete concurrency enabled by default
@MainActor
struct LogInView: View {
    @StateObject private var model = ViewModel()

    var body: some View {
        Button("Hello, world", action: startAuthentication)
    }

    func startAuthentication() {
        model.authenticate()
    }
}
```

```swift
// From src-44 §Complete concurrency enabled by default
var gigawatts = 1.21
```

```swift
// From src-44 §Complete concurrency enabled by default
struct House {
    static var motto = "Winter is coming"
}
```

```swift
// From src-44 §Complete concurrency enabled by default
struct XWing {
    @MainActor
    static var sFoilsAttackPosition = true
}

struct WarpDrive {
    static let maximumSpeed = 9.975
}

@MainActor
var idNumber = 24601

// Not recommended unless you're certain it's safe
nonisolated(unsafe) var britishCandy = ["Kit Kat", "Mars Bar", "Skittles", "Starburst", "Twix"]
```

```swift
// From src-44 §Complete concurrency enabled by default
@MainActor
class Logger {

}

@MainActor
class DataController {
    init(logger: Logger = Logger()) {

    }
}
```

## Caveats and pitfalls

- "passing argument of non-sendable type 'User' outside of main actor-isolated context may introduce data races." — the pre-Swift 6 warning produced by the example code (SRC: src-44 §Complete concurrency enabled by default).
- Marking a global with `nonisolated(unsafe)` is described as "Not recommended unless you're certain it's safe" (SRC: src-44 §Complete concurrency enabled by default).
- "if Swift 6 throws up concurrency warnings and errors about your code, those problems were there beforehand too — they just weren't being diagnosed automatically!" (SRC: src-44 §Complete concurrency enabled by default).
- Swift concurrency "remains a bit of a moving target" (SRC: src-44 §Complete concurrency enabled by default).

## Related claims worth verifying

- SE-0414 isolation regions — proposal referenced but not fully detailed here (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0430 `sending` keyword semantics — only mentioned briefly (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0420 isolated parameters / "same actor as caller" `async` functions — only mentioned briefly with no example (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0423 Objective-C concurrency interop — only mentioned briefly (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0401 actor inference for property wrappers — removal mentioned but not all consequences explored (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0412 global variable safety — full set of allowed remediations not exhaustively documented (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0411 isolated default values — only one example given (SRC: src-44 §Complete concurrency enabled by default). Likely needs another source.
- SE-0435 per-target Swift language mode setting — author unsure whether it ships in Swift 6 (SRC: src-44 §Where next?). Likely needs another source.
