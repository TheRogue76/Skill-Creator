---
id: src-20
url: https://developer.apple.com/videos/play/wwdc2021/10194/
title: Swift concurrency: Update a sample app
author: Apple — Ben Cohen
accessed: 2026-05-01
type: video
status: complete
transcript_url: null
---

## Key concepts

> "Being able to do that -- to look at this function and know certain things without having to go look at other parts of my program -- is what we call local reasoning, and it's a really important goal for Swift."
> (SRC: src-20 §06:00)

- A lot of the language features being introduced for concurrency in Swift 5.5 are about giving you more opportunity to reason locally about your code (SRC: src-20 §06:24).
- `await` reminds the reader that it's an async function call, and the code will suspend at this point and allow other code to run (SRC: src-20 §07:51).
- Asynchronous functions have a capability that synchronous functions don't have: the ability to give up control of the thread they're running on while they await; they have a separate way of handling their stack frame, and this isn't compatible with synchronous functions (SRC: src-20 §09:46).
- In Swift's concurrency model, there is a global actor called the main actor that coordinates all of its operations on the main thread (SRC: src-20 §24:02).
- Annotating a function with `@MainActor` requires that the caller switch to the main actor before this function is run (SRC: src-20 §28:23).
- "Outside of an actor, you can always run functions on that actor by awaiting them" (SRC: src-20 §29:54).
- Unlike the main actor (which is a global actor), an actor type can be instantiated multiple times (SRC: src-20 §33:31).
- Marking something as `nonisolated` tells the compiler that you're not going to touch any of the isolated state, and therefore the function can be called from anywhere (SRC: src-20 §38:22).
- The compiler will check that the `nonisolated` claim is true — accessing actor state from a nonisolated function is a compile error (SRC: src-20 §38:41).

## Behaviors and patterns

### Migration: completion handler → async/await (save operation)

- HealthKit's save method had an async equivalent; migration steps: remove the completion handler and write `await` in front of the method call (SRC: src-20 §07:38).
- A big benefit of async functions: they can throw; no more remembering to check an optional error — add `try` and wrap in a `do`/`catch` (SRC: src-20 §08:12).
- After conversion, the function no longer returns success/failure (which was duplicative with the error); the new function only either throws or succeeds (SRC: src-20 §09:16).
- You can rearrange code to keep the happy path at the top and handle errors in the catch (SRC: src-20 §08:57).
- Calling an asynchronous function from a synchronous function does not work; one option is to make the caller async too (SRC: src-20 §09:32).
- Making a function async pushes the problem up the call chain to the caller (SRC: src-20 §10:21).

### Migration technique: localize changes with `Task`

- To call an async function from a synchronous function without making the caller async, spin off a new asynchronous task which is allowed to call async functions (SRC: src-20 §10:48).
- An async task is "very similar to calling async on the global dispatch queue"; you can't return a value back from it to the outer function because the block executes concurrently (SRC: src-20 §11:04).
- Whatever you do with the detached closure needs to be self-contained (SRC: src-20 §11:16).
- You need to be careful not to touch global state that might get mutated simultaneously from other threads — otherwise you can accidentally introduce new race conditions by adding the new task (SRC: src-20 §11:28).

### Migration technique: "Create Async Alternative" refactoring

- Create a second async version of the function while keeping the completion handler version, so other parts of the code that call it with a completion handler keep working while you refactor (SRC: src-20 §12:35).
- Use the "Create Async Alternative" refactoring action available in the Code Action menu (Command-Shift-A) (SRC: src-20 §12:51).
- The refactoring adds a second async version and replaces the original completion-handler body with code that creates a new async task and awaits the async version (SRC: src-20 §13:12).
- The async refactoring adds a deprecation warning to the original function — these warnings guide you to parts of code that could next benefit from refactoring (SRC: src-20 §13:37).

### Caveat: completion-handler callbacks happen on arbitrary threads

- A completion-handler callback can happen on an arbitrary thread, so you need to know that the code inside it is thread-safe (SRC: src-20 §13:59).
- An async task also runs on an arbitrary thread similar to a dispatch callback, so the forwarding (shim) version has similar problems to the completion-handler version (SRC: src-20 §14:58).
- Just because you've converted a function to async does not mean you're free from race conditions; you should be aware of the risk of introducing new race conditions if you only refactor to introduce async functions (SRC: src-20 §15:18).

### Async surfaces hidden bugs

- With completion handlers, an early return without calling the completion handler would leave the caller hanging — probably a bug; async functions force you to return a value, so the compiler raises an error you can resolve (SRC: src-20 §15:58).

### `withCheckedThrowingContinuation` (continuation pattern)

- When the SDK's completion handler is on a sub-object (e.g. a query) but you want to await the overall execution, create a single async helper function that both creates the query and executes it, using a continuation (SRC: src-20 §19:08).
- The helper function is `async` so it can be awaited, and `throws` because the query operation can fail (SRC: src-20 §20:17).
- Have the helper return the useful values currently being passed into the completion handler (SRC: src-20 §20:26).
- Inside the helper, return the result of `try await withCheckedThrowingContinuation { ... }` (SRC: src-20 §21:13).
- `withCheckedThrowingContinuation` takes a block that takes a continuation; move the original logic inside the block (SRC: src-20 §21:29).
- Use the continuation to pass data back: `resume` throwing the error, or `resume` returning the values that were received into the completion handler (SRC: src-20 §21:46).

### `MainActor.run` and replacing `DispatchQueue.main.async`

- Replace a `DispatchQueue.main.async` call with `MainActor.run`, which takes a block of code to run on the main actor (SRC: src-20 §24:06).
- `MainActor.run` is an async function, so you need to `await` it; awaiting is necessary because the function may need to suspend until the main thread is ready (SRC: src-20 §24:34).
- Awaiting `MainActor.run` lets you remove the completion handler and instead return a value from the enclosing async function (SRC: src-20 §24:57).
- `await` on a synchronous function indicates that the function we're in may need to suspend to get itself onto the main actor — similar to `DispatchQueue.sync`, except the function suspends instead of blocking and resumes after the call to the main thread is complete (SRC: src-20 §30:22).
- `MainActor.run` is still useful to group multiple calls on the main actor so that no suspensions happen between them — e.g. for UI updates such as table-view entry updates where you don't want the main run loop to turn between operations (SRC: src-20 §30:51).

### Closure captures and shared mutable state

- A new compiler error occurs only inside async functions: closures in Swift capture variables by reference, so capturing a mutable variable creates the possibility for shared mutable state and race conditions (SRC: src-20 §25:35).
- One fix: add the variable to the closure's capture list so it's captured as a copy (SRC: src-20 §26:01).
- Often it's better to avoid the problem by not having mutable variables in the first place — change `var` to `let` by setting the value once (e.g. via if/else or nil-coalescing) (SRC: src-20 §26:21).

### `@MainActor` instead of `assert(Thread.isMainThread)`

- Adopt asserting that a function runs on the main thread in your existing code (SRC: src-20 §27:32).
- Limitations of asserts: you might forget them; you can't assert on access to stored properties without lots of boilerplate; better to let the compiler enforce these rules (SRC: src-20 §27:58).
- Annotate a function with `@MainActor` so the compiler won't let it be called from anywhere other than on the main thread; the assertion can be removed (SRC: src-20 §28:23).
- Mental model: `@MainActor` is like optional values — instead of nil checks, the compiler enforces what actor you're running on (SRC: src-20 §29:20).

### Converting a class to an actor

- For an entire back-end class, instead of putting everything on the main actor, change the class itself to be an actor — leaves the main thread free for UI work (SRC: src-20 §32:32).
- Practical ordering: first convert the class's methods to async, then make it into an actor — easier than starting with the actor conversion (SRC: src-20 §35:23).
- Methods explicitly placed on the main actor cannot touch the actor's stored properties; this often signals the function belongs on a different type (e.g. on the model itself rather than the controller) (SRC: src-20 §35:45).
- If a function on an actor doesn't touch any of the actor's isolated state, mark it `nonisolated` so it can be called from anywhere; the actor switch happens automatically when it awaits the async version (SRC: src-20 §38:02).

### Compiler-error discipline during migration

- Errors guide you to places that need updating; resist mashing the fix-it button when you don't understand the change (SRC: src-20 §34:08).
- Beware of cascading errors: making a method async or putting it on the main actor often generates more errors at call sites; tempting fixes can lead to overwhelm (SRC: src-20 §34:30).
- Keep the change isolated, do one step at a time with the project compiling and running in between; add shims to allow old code to keep working even if you delete them later (SRC: src-20 §35:01).

### Factoring background work into a separate actor

- Pattern: when a queue is used to coordinate specific activities but the rest of the class needs to be on the main thread, factor the background code into a separate actor (SRC: src-20 §40:23).
- Replace a background `DispatchQueue` with an instance of a new private actor (e.g. `CoffeeDataStore`) (SRC: src-20 §41:17).
- The way actors relay information is by passing values between each other — instead of reaching for a property of the model, pass `currentDrinks` as an argument to the actor's save function (SRC: src-20 §42:05).
- State mutated by both save and load needs to be moved onto the actor that protects it (SRC: src-20 §42:35).
- Properties used only by the moved methods can be moved over as private helpers on the new actor (SRC: src-20 §42:38).

### Async makes "synchronous I/O on main thread" hacks unnecessary

- Synchronous parts in a chain (e.g. `didSet` → synchronous save) can force synchronous I/O on the main thread, which you should never do even when the app is running in the background (SRC: src-20 §44:27).
- WatchKit's `handle(backgroundTasks:)` requires you to call `setTaskCompletedWithSnapshot` only after all work is done; you can't have I/O still running, because the watch app will be suspended (SRC: src-20 §45:41).
- "Asynchrony forces global reasoning throughout your code" — completion handlers ripple synchronous constraints up the chain (SRC: src-20 §46:11).
- With async, you can't propagate a completion handler through a `didSet` (it doesn't take arguments); converting synchronous methods to async is much easier (SRC: src-20 §46:59).
- Migration: change a `@Published` `didSet` save trigger into an explicit async function (e.g. `drinksUpdated()`) the caller awaits after updating the property (SRC: src-20 §47:26).

### Atomicity and `await` boundaries

- A read-modify-write on shared state must happen atomically — between `await`s the function can suspend and other code can mutate the state, so the entire mutation and writeback must happen before any awaits, or other functions could leave state inconsistent (SRC: src-20 §49:12).

### Putting an `ObservableObject` model on the main actor

- A class that implements `ObservableObject` and has a `@Published` property is a good candidate for the main actor: properties published to a SwiftUI view must only be updated on the main thread (SRC: src-20 §39:22).
- Putting the model on the main actor guarantees all access to its properties is on the main thread; it also means async calls from the actor will run on the actor, so other `@MainActor` annotations on its methods can be removed (SRC: src-20 §54:53).

### Why some call sites compile without changes

- SwiftUI views accessing shared state via `EnvironmentObject` or `@ObservedObject` are themselves inferred to be on the main actor, so their methods can call into a `@MainActor` model without `await` (SRC: src-20 §56:47).
- WatchKit extension delegates that are guaranteed to be called on the main thread are annotated by WatchKit as running on the main actor and can call into the model directly (SRC: src-20 §56:58).

### Final completion-handler cleanup with `Task { ... }`

- You can wrap a remaining completion-handler section in a new asynchronous task; if the enclosing handler runs on the main thread, the task also runs on the main thread (SRC: src-20 §57:43).
- Once `await` returns, all work inside is complete (because nested awaits propagate), so you can confidently call `setTaskCompleted` knowing all I/O is finished (SRC: src-20 §59:08).
- Eliminating completion handlers lets you compose functions together — you can move an `await` directly into an `if` statement (SRC: src-20 §58:41).

## Code examples

```swift
// From src-20 §07:38 — calling an async throwing HealthKit save
do {
    try await store.save(caffeineSample)
    // success logging on the happy path
} catch {
    // handle error
}
```

```swift
// From src-20 §10:48 — localize change by spawning a Task
async {
    await save()
}
```

```swift
// From src-20 §21:13 — withCheckedThrowingContinuation wrapping a query API
func queryHealthKit() async throws -> ([Sample], Anchor?) {
    return try await withCheckedThrowingContinuation { continuation in
        // build the query; in the original completion handler:
        //   if let error = error { continuation.resume(throwing: error) }
        //   else { continuation.resume(returning: (samples, anchor)) }
        // then execute the query
    }
}
```

```swift
// From src-20 §24:06 — replace DispatchQueue.main.async with MainActor.run
await MainActor.run {
    // code that must run on the main thread
}
```

```swift
// From src-20 §28:23 — @MainActor on a function
@MainActor
func updateModel(/* ... */) {
    // compiler enforces caller is on main actor
}
```

```swift
// From src-20 §33:31 — convert class to actor
actor HealthKitController {
    // stored properties are now isolated to the actor
}
```

```swift
// From src-20 §38:15 — nonisolated shim that forwards to the async version
nonisolated func save(_ value: Sample, completion: @escaping (Bool) -> Void) {
    Task {
        // calls the actor-isolated async version
        await save(value)
        completion(true)
    }
}
```

```swift
// From src-20 §47:36 — replace didSet save with explicit async drinksUpdated
@Published private(set) var currentDrinks: [Drink] = []

func drinksUpdated() async {
    await store.save(currentDrinks)
}

// caller updates currentDrinks then awaits drinksUpdated()
```

```swift
// From src-20 §54:53 — put the ObservableObject model on the main actor
@MainActor
final class CoffeeData: ObservableObject {
    @Published private(set) var currentDrinks: [Drink] = []
    // ...
}
```

```swift
// From src-20 §57:43 — wrap remaining completion-handler code in a Task
backgroundTask.handle { task in
    Task {
        if await loadNewDataFromHealthKit() {
            // all I/O complete here
        }
        task.setTaskCompleted(/* ... */)
    }
}
```

## Caveats and pitfalls

- "Just because we've converted this function to async does not mean we're free from race conditions. In fact, you should be aware of the risk of introducing new race conditions into your code if you only perform refactoring to introduce async functions." (SRC: src-20 §15:18)
- An async task runs on an arbitrary thread similar to a dispatch callback; mutating shared state from it can introduce new race conditions (SRC: src-20 §54:05).
- Closures capture variables by reference; capturing a mutable variable in an async context creates the possibility for shared mutable state and race conditions (SRC: src-20 §25:35).
- Asserts that you're on the main thread are easy to forget and can't cover stored-property access without lots of boilerplate — prefer compiler enforcement via `@MainActor` (SRC: src-20 §27:58).
- "Resist the temptation to mash the fix-it button when you're not sure how or why it'll fix the issue." (SRC: src-20 §34:22)
- Cascading compiler errors can overwhelm — keep changes isolated and add shims so old code keeps working during migration (SRC: src-20 §34:30).
- Never block the main thread to perform an I/O operation like saving, even when your app is running in the background (SRC: src-20 §44:31).
- WatchKit `handle(backgroundTasks:)` requires that all work be done before calling `setTaskCompletedWithSnapshot`, because the watch app will be suspended (SRC: src-20 §45:57).
- A read-modify-write on shared state must happen entirely before any `await`, otherwise other functions can run between suspensions and produce inconsistent state (SRC: src-20 §49:43).

## Related claims worth verifying

- Mentions structured concurrency with task groups as a Swift 5.5 feature not covered in this talk; points to the associated structured-concurrency talk (SRC: src-20 §59:23). Likely needs another source.
- Mentions async sequences as a Swift 5.5 feature not covered (SRC: src-20 §60:33). Likely needs another source.
- Mentions "great new asynchronous APIs in the SDK" without enumerating them (SRC: src-20 §60:35). Likely needs another source.
- Mentions an "under-the-hood" companion talk that explores the implementation in detail (SRC: src-20 §59:55). Likely needs another source.
- References a more in-depth explanation of async/await and actors in other talks (SRC: src-20 §04:04). Likely needs another source.
