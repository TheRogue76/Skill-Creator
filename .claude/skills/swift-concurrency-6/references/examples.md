# Code examples

Annotated Swift snippets demonstrating async/await, Tasks, actors, Sendable, continuations, and Swift 6 / 6.2 concurrency configuration.

## Defining and calling an async function

```swift
func listPhotos(inGallery name: String) async -> [String] {
    let result = // ... some asynchronous networking code ...
    return result
}

let photoNames = await listPhotos(inGallery: "Summer Vacation")
let sortedNames = photoNames.sorted()
let name = sortedNames[0]
let photo = await downloadPhoto(named: name)
show(photo)
```

## async and throws together

```swift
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

## Calling async functions in parallel via async let

```swift
async let firstPhoto = downloadPhoto(named: photoNames[0])
async let secondPhoto = downloadPhoto(named: photoNames[1])
async let thirdPhoto = downloadPhoto(named: photoNames[2])

let photos = await [firstPhoto, secondPhoto, thirdPhoto]
show(photos)
```

## TaskGroup for dynamic concurrency

```swift
await withTaskGroup(of: Data.self) { group in
    let photoNames = await listPhotos(inGallery: "Summer Vacation")
    for name in photoNames {
        group.addTask {
            return await downloadPhoto(named: name)
        }
    }

    for await photo in group {
        show(photo)
    }
}
```

## Cooperative cancellation in a loop

```swift
func fetchThumbnails(for ids: [String]) async throws -> [String: UIImage] {
    var thumbnails: [String: UIImage] = [:]
    for id in ids {
        try Task.checkCancellation()
        thumbnails[id] = try await fetchOneThumbnail(withID: id)
    }
    return thumbnails
}
```

## Defining an actor

```swift
actor BankAccount {
  let accountNumber: Int
  var balance: Double

  init(accountNumber: Int, initialDeposit: Double) {
    self.accountNumber = accountNumber
    self.balance = initialDeposit
  }
}
```

## Cross-actor async transfer with internal mutation

```swift
extension BankAccount {
  func transfer(amount: Double, to other: BankAccount) async throws {
    assert(amount > 0)

    if amount > balance {
      throw BankError.insufficientFunds
    }

    print("Transferring \(amount) from \(accountNumber) to \(other.accountNumber)")

    balance = balance - amount
    await other.deposit(amount: amount)
  }
}
```

## Sendable closure literal

```swift
let sendableClosure = { @Sendable (number: Int) -> String in
    if number > 12 {
        return "More than a dozen."
    } else {
        return "Less than a dozen"
    }
}
```

## Sendable struct and conditional Sendable conformance

```swift
struct Book: Sendable {
    var title: String
    var authors: [Author]
}
```

```swift
struct Pair<T, U> {
    var first: T
    var second: U
}

extension Pair: Sendable where T: Sendable, U: Sendable { }
```

## Bridging a callback-based API with withCheckedThrowingContinuation

```swift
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

## Swift Package using Swift 6 mode with one Swift 5 target

```swift
// swift-tools-version: 6.0

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(name: "FullyMigrated"),
        .target(
            name: "NotQuiteReadyYet",
            swiftSettings: [
                .swiftLanguageMode(.v5)
            ]
        )
    ]
)
```

## Setting default isolation per target via SwiftSetting

```swift
let package = Package(
    name: "Test",
    products: [
        .library(name: "Test", targets: ["Test"]),
    ],
    targets: [
        .target(
            name: "Test",
            swiftSettings: [
                .defaultIsolation(MainActor.self)
            ]
        ),
    ]
)
```

## Enabling approachable-concurrency upcoming features in a Swift package

```swift
// swift-tools-version: 6.2

.target(
    name: "YourPackageTarget",
    swiftSettings: [
        .enableUpcomingFeature("DisableOutwardActorInference"),
        .enableUpcomingFeature("GlobalActorIsolatedTypesUsability"),
        .enableUpcomingFeature("InferIsolatedConformances"),
        .enableUpcomingFeature("InferSendableFromCaptures"),
        .enableUpcomingFeature("NonisolatedNonsendingByDefault")
    ]
)
```

## nonisolated(nonsending) and @concurrent

```swift
class NotSendable {
  nonisolated(nonsending)
  func performAsync() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.performAsync() // okay
  }
}
```

```swift
class NotSendable {
  @concurrent
  func alwaysSwitch() async { ... }
}

actor MyActor {
  let x: NotSendable

  func call() async {
    await x.alwaysSwitch() // error
  }
}
```

## Default isolation MainActor with nested behaviors

```swift
// Built with -default-isolation MainActor

// @MainActor
func f() {}

// @MainActor
class C {
  // @MainActor
  init() { ... }

  // @MainActor
  deinit { ... }

  // @MainActor
  struct Nested { ... }

  // @MainActor
  static var value = 10
}

@globalActor
actor MyActor {
  // nonisolated
  init() { ... }
}
```

## Common compiler-error fix: global var

```swift
// fix: isolate to a global actor
@MainActor
var supportedStyleCount = 42
```

```swift
// fix: nonisolated(unsafe) with external synchronization
/// This value is only ever accessed while holding `styleLock`.
nonisolated(unsafe) var supportedStyleCount = 42
```

## Non-isolated deinit fix

```swift
// fix: unstructured Task capturing isolated value (not self)
actor BackgroundStyler {
    private let store = StyleStore()

    deinit {
        Task { [store] in
            await store.stopNotifications()
        }
    }
}
```

## @preconcurrency import

```swift
@preconcurrency import Auth0
```

## Isolated conformance (SE-0470)

```swift
@MainActor
class User: @MainActor Equatable {
    var id: UUID
    var name: String

    init(name: String) {
        self.id = UUID()
        self.name = name
    }

    static func ==(lhs: User, rhs: User) -> Bool {
        lhs.id == rhs.id
    }
}
```

## MainActor.assumeIsolated for legacy delegate APIs

```swift
// Older delegate API on @MainActor with assumeIsolated
@MainActor
class CoffeeLocationDelegate: NSObject, CLLocationManagerDelegate {
    init() {
        let manager = CLLocationManager()
        manager.delegate = self
    }

    nonisolated func locationManager(_ manager: CLLocationManager,
                                     didUpdateLocations locations: [CLLocation]) {
        MainActor.assumeIsolated {
            // main-actor work
        }
    }
}
```

## Approachable concurrency code-along: nonisolated struct + @concurrent

```swift
// decoupling PhotoProcessor from MainActor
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
