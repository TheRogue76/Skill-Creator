---
id: src-2
url: https://developer.apple.com/documentation/swift/updating_an_app_to_use_swift_concurrency
title: Updating an App to Use Swift Concurrency | Apple Developer Documentation
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "Swift concurrency provides a standard set of language tools and techniques for concurrent programming."
> (SRC: src-2 §Overview)

- The article frames migration as incremental: existing projects built with other concurrency frameworks/techniques don't have to be converted all at once; specific refactoring techniques convert code one piece at a time (SRC: src-2 §Overview).
- Sample provides two versions of the Coffee Tracker app — original (completion handlers + dispatch queues) and updated (Swift concurrency: `async` functions + actors) — to compare side by side (SRC: src-2 §Overview).

## Behaviors and patterns

- In SDKs that support Swift concurrency, frameworks add `async`-`await` versions of most functions that previously took completion handlers; updating call sites to those versions removes completion handlers (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- Suspension is introduced by adding the `await` keyword to a call (e.g. `store.save()`); execution resumes after the `await` completes (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- An `async` function can also be a throwing function; call it by prepending `try await` and wrap the call in a `do-catch` instead of using an `Error?` parameter on a completion handler (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- When an SDK call still requires a completion handler (e.g. `HKAnchoredObjectQuery`'s `resultsHandler`), use `withCheckedThrowingContinuation` to bridge it; resume the continuation with the result or with a thrown error (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- The `await` in the bridged case is on the outer `HKHealthStore.execute(_:)` call, while the inner completion handler resumes the continuation (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- To protect stored properties on a controller accessed asynchronously, change the type from a `class` to an `actor` (the article does this for `HealthKitController`) (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- Calls to `async` functions from synchronous functions are made by creating new asynchronous tasks via `Task { ... }`, which can use `await` to wait for completion (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods).
- To ensure all updates to an `@Published` property feeding SwiftUI views are made on the main thread, place the owning `ObservableObject` class on the main actor with `@MainActor` (SRC: src-2 §Put the Coffee Data Class on the Main Actor).
- Synchronous IO (e.g. `load`/`save`) is factored out into a separate `CoffeeDataStore` actor so that work runs away from the main thread; the main-actor model type uses `await` to call into the store, allowing other work on the main thread during IO (SRC: src-2 §Put the Coffee Data Class on the Main Actor).
- The two types communicate by passing arrays of `Drink` values; `Drink` is a value type (a structure), so the array is passed as a value (SRC: src-2 §Put the Coffee Data Class on the Main Actor).
- To make all methods asynchronous, replace the `currentDrinks` property's `didSet` with `private(set)` and add a new `async` method `drinksUpdated`; move `didSet` code into `drinksUpdated` and `await` the call after every site that sets `currentDrinks` (SRC: src-2 §Put the Coffee Data Class on the Main Actor).
- `drinksUpdated()` is updated to call into the `CoffeeDataStore` actor with `await`, and the `CoffeeDataStore` actor saves data on a background thread (SRC: src-2 §Put the Coffee Data Class on the Main Actor).
- Calls to the `CoffeeData` object from SwiftUI views don't require `await` because those views are also on the main actor due to their use of `@EnvironmentObject` (SRC: src-2 §Put the Coffee Data Class on the Main Actor).
- Several `CLKComplicationDataSource` methods that took completion handlers can be replaced with their `async` equivalents (SRC: src-2 §Replace Delegates and Completion Handlers with Async Methods).

## Code examples

```swift
// From src-2 §Convert Completion Handlers to Use Asynchronous Methods
// Save the sample to the HealthKit store.
do {
    try await store.save(caffeineSample)
    self.logger.debug("\(mgCaffeine) mg Drink saved to HealthKit")
} catch {
    self.logger.error("Unable to save \(caffeineSample) to the HealthKit store: \(error.localizedDescription)")
}
```

```swift
// From src-2 §Convert Completion Handlers to Use Asynchronous Methods
private func queryHealthKit() async throws -> ([HKSample]?, [HKDeletedObject]?, HKQueryAnchor?) {
    return try await withCheckedThrowingContinuation { continuation in
        // Create a predicate that only returns samples created within the last 24 hours.
        let endDate = Date()
        let startDate = endDate.addingTimeInterval(-24.0 * 60.0 * 60.0)
        let datePredicate = HKQuery.predicateForSamples(withStart: startDate, end: endDate, options: [.strictStartDate, .strictEndDate])

        // Create the query.
        let query = HKAnchoredObjectQuery(
            type: caffeineType,
            predicate: datePredicate,
            anchor: anchor,
            limit: HKObjectQueryNoLimit) { (_, samples, deletedSamples, newAnchor, error) in

            // When the query ends, check for errors.
            if let error = error {
                continuation.resume(throwing: error)
            } else {
                continuation.resume(returning: (samples, deletedSamples, newAnchor))
            }

        }
        store.execute(query)
    }
}
```

```swift
// From src-2 §Convert Completion Handlers to Use Asynchronous Methods
actor HealthKitController {
```

```swift
// From src-2 §Convert Completion Handlers to Use Asynchronous Methods
// Handle background refresh tasks.
case let backgroundTask as WKApplicationRefreshBackgroundTask:

    Task {
        // Check for updates from HealthKit.
        let model = CoffeeData.shared

        let success = await model.healthKitController.loadNewDataFromHealthKit()

        if success {
            // Schedule the next background update.
            scheduleBackgroundRefreshTasks()
            self.logger.debug("Background Task Completed Successfully!")
        }

        // Mark the task as ended, and request an updated snapshot, if necessary.
        backgroundTask.setTaskCompletedWithSnapshot(success)
    }
```

```swift
// From src-2 §Put the Coffee Data Class on the Main Actor
@MainActor
class CoffeeData: ObservableObject {
```

```swift
// From src-2 §Replace Delegates and Completion Handlers with Async Methods
// Define whether the complication is visible when the watch is unlocked.
func privacyBehavior(for complication: CLKComplication) async -> CLKComplicationPrivacyBehavior {
    // This is potentially sensitive data. Hide it on the lock screen.
    .hideOnLockScreen
}
```

## Related claims worth verifying

- Article references WWDC21 session as the companion video walkthrough (SRC: src-2 §Overview). Likely needs another source for the step-by-step rationale shown in the talk.
- Article uses `withCheckedThrowingContinuation` but does not contrast checked vs. unchecked continuations or describe resume-exactly-once requirements (SRC: src-2 §Convert Completion Handlers to Use Asynchronous Methods). Likely needs another source.
- Article mentions `@EnvironmentObject` putting SwiftUI views on the main actor without elaborating on the rule for other view-injection mechanisms (SRC: src-2 §Put the Coffee Data Class on the Main Actor). Likely needs another source.
