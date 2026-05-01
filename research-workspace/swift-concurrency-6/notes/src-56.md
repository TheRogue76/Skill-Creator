---
id: src-56
url: https://github.com/swiftlang/swift-migration-guide/blob/main/Guide.docc/CommonProblems.md
title: Common Compiler Errors / Common Problems (Swift 6 Migration Guide)
author: null
accessed: 2026-05-01
type: repo
status: complete
transcript_url: null
---

## Key concepts

> "The data isolation guarantees made by the compiler affect all Swift code. This means complete concurrency checking can surface latent issues, even in Swift 5 code that doesn't use any concurrency language features directly. With the Swift 6 language mode enabled, some of these potential issues can also become errors."
> (SRC: src-56 §Common Compiler Errors)

> "Global state, including static variables, are accessible from anywhere in a program. This visibility makes them particularly susceptible to concurrent access."
> (SRC: src-56 §Unsafe Global and Static Variables)

> "A protocol defines requirements that a conforming type must satisfy, including static isolation. This can result in isolation mismatches between a protocol's declaration and conforming types."
> (SRC: src-56 §Protocol Conformance Isolation Mismatch)

> "The compiler will only permit a value to move from one isolation domain to another when it can prove it will not introduce data races."
> (SRC: src-56 §Crossing Isolation Boundaries)

> "Many value types consist entirely of `Sendable` properties. The compiler will treat types like this as implicitly `Sendable`, but _only_ when they are non-public."
> (SRC: src-56 §Implicitly-Sendable Types)

> "A `Sendable` conformance is part of a type's public API contract, which is up to you to declare."
> (SRC: src-56 §Implicitly-Sendable Types)

> "Even if a type has actor isolation, deinitializers are _always_ non-isolated."
> (SRC: src-56 §Non-Isolated Deinitialization)

## Behaviors and patterns

### Unsafe Global and Static Variables — Sendable Types

- A non-isolated, mutable global variable like `var supportedStyleCount = 42` produces the Swift 6 error: "global variable 'supportedStyleCount' is not concurrency-safe because it is non-isolated global shared mutable state" (SRC: src-56 §Sendable Types).
- The compiler emits three notes alongside the error: convert to `let`, restrict to the main actor, or unsafely mark as concurrency-safe if accesses are protected by external synchronization (SRC: src-56 §Sendable Types).
- Two functions with different isolation domains accessing the variable risks a data race; e.g., `printSupportedStyles()` on `@MainActor` could run concurrently with `addNewStyle()` from another isolation domain (SRC: src-56 §Sendable Types).
- Fix option 1: change the variable's isolation, e.g., annotate with `@MainActor` so all accesses occur in one isolation domain (SRC: src-56 §Sendable Types).
- Fix option 2: change `var` to `let` so the compiler can statically disallow mutation, guaranteeing safe read-only access (SRC: src-56 §Sendable Types).
- Fix option 3: express the value as a computed property that consistently returns the same constant; "this is semantically equivalent to a `let` constant as far as observable values/effects are concerned" (SRC: src-56 §Sendable Types).
- Fix option 4: if synchronization invisible to the compiler protects access, use `nonisolated(unsafe)` to disable isolation checking for the variable (SRC: src-56 §Sendable Types).

### Unsafe Global and Static Variables — Non-Sendable Types

- Global reference types are typically not `Sendable`, presenting an additional challenge beyond mutability (SRC: src-56 §Non-Sendable Types).
- For `class WindowStyler { ... static let defaultStyler = WindowStyler() }`, the problem is not mutability — it is that `WindowStyler` is non-`Sendable`, making its internal state unsafe to share across isolation domains (SRC: src-56 §Non-Sendable Types).
- The compiler only permits cross-isolation accesses with `Sendable` types (SRC: src-56 §Non-Sendable Types).
- Fix: isolate the variable to a single domain using a global actor, or add a `Sendable` conformance directly (SRC: src-56 §Non-Sendable Types).

### Protocol Conformance Isolation Mismatch — Under-Specified Protocol

- A protocol with no explicit isolation implies non-isolated; non-isolated protocol requirements can be called from generic code in any isolation domain (SRC: src-56 §Under-Specified Protocol).
- If a synchronous, non-isolated requirement is implemented by a conforming type that accesses actor-isolated state, Swift 6 produces the error: "main actor-isolated instance method 'applyStyle()' cannot be used to satisfy nonisolated protocol requirement", with the note "add 'nonisolated' to 'applyStyle()' to make this instance method not isolated to the actor" (SRC: src-56 §Under-Specified Protocol).
- The mismatch may indicate the protocol itself "actually _should_ be isolated, but has not yet been updated for concurrency" (SRC: src-56 §Under-Specified Protocol).

### Adding Isolation (fix for under-specified protocol)

- "If protocol requirements are always called from the main actor, adding `@MainActor` is the best solution." (SRC: src-56 §Adding Isolation)
- Two ways to isolate a protocol requirement to the main actor: mark the entire protocol with `@MainActor`, or mark per-requirement (SRC: src-56 §Adding Isolation).
- Marking a protocol with a global actor attribute infers isolation for the entire scope of the conformance; this can apply to a conforming type as a whole if the conformance is not declared in an extension (SRC: src-56 §Adding Isolation).
- Per-requirement isolation has a narrower impact, applying only to the implementation of that specific requirement, and "should be favored if it makes sense to have conforming types that aren't necessarily also tied to the same global actor" (SRC: src-56 §Adding Isolation).
- Use `@preconcurrency` to stage in diagnostics caused by adding global actor isolation on a protocol; this preserves source compatibility with clients that have not yet begun adopting concurrency (SRC: src-56 §Adding Isolation).

### Asynchronous Requirements

- "For methods that implement synchronous protocol requirements the isolation of implementations must match exactly. Making a requirement _asynchronous_ offers more flexibility for conforming types." (SRC: src-56 §Asynchronous Requirements)
- "It's possible to satisfy a non-isolated `async` protocol requirement with an isolated method" — safe because generic code must always call the method asynchronously, allowing isolated implementations to switch actors before accessing isolated state (SRC: src-56 §Asynchronous Requirements).
- Trade-off: changing a method to async can have significant impact at every call site; parameters and return values may need to cross isolation boundaries, possibly requiring significant structural changes (SRC: src-56 §Asynchronous Requirements).

### Preconcurrency Conformance

- "Annotating a protocol conformance with `@preconcurrency` makes it possible to suppress errors about any isolation mismatches." (SRC: src-56 §Preconcurrency Conformance)
- This inserts runtime checks to ensure the static isolation of the conforming class is always enforced (SRC: src-56 §Preconcurrency Conformance).

### Isolated Conforming Type — Non-Isolated

- A `nonisolated` function on an isolated conforming type can satisfy a non-isolated protocol requirement; the constraint is that isolated state and functions become unavailable inside that implementation (SRC: src-56 §Non-Isolated).
- Useful especially when the function is used as a source of instance-independent configuration (SRC: src-56 §Non-Isolated).

### Conformance by Proxy

- "It's possible to use an intermediate type to help address static isolation differences. This can be particularly effective if the protocol requires inheritance by its conforming types." (SRC: src-56 §Conformance by Proxy)
- Example case: a protocol inherits from a class (`UIStyler`) but actors cannot have class-based inheritance, so a new class type (`CustomWindowStyle: UIStyler`) is introduced and the conformance is added via extension (SRC: src-56 §Conformance by Proxy).
- "Incorporating will be easiest if the conformance is only used internally by `WindowStyler`." (SRC: src-56 §Conformance by Proxy)

### Crossing Isolation Boundaries — Implicitly-Sendable Types

- A `public` value type with all-`Sendable` stored properties does not implicitly conform to `Sendable` because conformance is part of public API contract (SRC: src-56 §Implicitly-Sendable Types).
- Passing such a non-Sendable public type across isolation boundaries produces: "sending 'backgroundColor' risks causing data races" / "sending task-isolated 'backgroundColor' to main actor-isolated global function 'applyBackground' risks causing data races between main actor-isolated and task-isolated uses" (SRC: src-56 §Implicitly-Sendable Types).
- Straightforward fix: make `Sendable` conformance explicit on the public type (SRC: src-56 §Implicitly-Sendable Types).
- "Even when trivial, adding `Sendable` conformance should always be done with care. Remember that `Sendable` is a guarantee of thread-safety and removing the conformance is an API-breaking change." (SRC: src-56 §Implicitly-Sendable Types)

### Preconcurrency Import

- When the type in another module is actually `Sendable` but you cannot modify its definition, use `@preconcurrency import` to downgrade diagnostics until the library is updated (SRC: src-56 §Preconcurrency Import).
- With `@preconcurrency import`, the type remains non-`Sendable`, but the Swift 6 error is downgraded to a warning, and the Swift 5 language mode produces no diagnostics at all (SRC: src-56 §Preconcurrency Import).

### Latent Isolation

- "Sometimes the _apparent_ need for a `Sendable` type can actually be the symptom of a more fundamental isolation problem. The only reason a type needs to be `Sendable` is to cross isolation boundaries. If you can avoid crossing boundaries altogether, the result can often be both simpler and a better reflection of the true nature of your system." (SRC: src-56 §Latent Isolation)
- Fix: instead of making types Sendable, apply `@MainActor` to the calling function so there is no isolation boundary for the non-Sendable type to cross (SRC: src-56 §Latent Isolation).
- "Lack of `MainActor` isolation like this is, by far, the most common form of latent isolation." (SRC: src-56 §Latent Isolation)
- "It is completely normal for programs with a user interface to have a large set of `MainActor`-isolated state. Concerns around long-running _synchronous_ work can often be addressed with just a handful of targeted `nonisolated` functions." (SRC: src-56 §Latent Isolation)

### Computed Value

- Instead of passing a non-Sendable type across a boundary, use a `@Sendable` function that creates the needed values; "By using `@Sendable` function that can compute the value, the lack of sendability is side-stepped entirely." (SRC: src-56 §Computed Value)

### Sending Argument

- "The compiler will permit non-`Sendable` values to cross an isolation boundary if the compiler can prove it can be done safely. Functions that explicitly state they require this can use the values within their implementations with less restrictions." (SRC: src-56 §Sending Argument)
- A `sending` argument imposes some restrictions at call sites, but can be easier or more appropriate than adding a `Sendable` conformance, and works for types you do not control (SRC: src-56 §Sending Argument).

### Sendable Conformance — four ways

- "You can make a type `Sendable` in four ways." (SRC: src-56 §Sendable Conformance)
  1. Global Isolation
  2. Actors
  3. Manual Synchronization
  4. (Sendable Reference Types — checked Sendable on a class)

#### Global Isolation

- Adding global isolation (e.g., `@MainActor`) to any type makes it implicitly `Sendable`; accesses from other isolation domains must be done asynchronously (SRC: src-56 §Global Isolation).

#### Actors

- "Actors have an implicit `Sendable` conformance because their properties are protected by actor isolation." (SRC: src-56 §Actors)
- Actors get their own isolation domain and can work freely with non-Sendable types internally (SRC: src-56 §Actors).
- Trade-offs: isolated methods must be async, requiring async contexts at call sites; data crossing the actor boundary may itself need Sendable types (SRC: src-56 §Actors).
- Moving both non-Sendable data and operations into the actor avoids crossing boundaries and provides a Sendable interface (SRC: src-56 §Actors).

#### Manual Synchronization

- A type already doing manual synchronization can be marked `@unchecked Sendable` to express this to the compiler (SRC: src-56 §Manual Synchronization).
- "You should not feel compelled to remove the use of queues, locks, or other forms of manual synchronization to integrate with Swift's concurrency system." (SRC: src-56 §Manual Synchronization)
- "As a general rule, if a type isn't already thread-safe, attempting to make it `Sendable` should not be your first approach. It is often easier to try other techniques first, falling back to manual synchronization only when truly necessary." (SRC: src-56 §Manual Synchronization)

#### Retroactive Sendable Conformance

- Dependencies that use manual synchronization (visible only via documentation) can have an `@unchecked Sendable` conformance added retroactively, e.g., `extension ColorComponents: @retroactive @unchecked Sendable {}` (SRC: src-56 §Retroactive Sendable Conformance).
- "Because `Sendable` is a marker protocol, a retroactive conformance does not have direct binary compatibility issues. However, it should still be used with extreme caution." (SRC: src-56 §Retroactive Sendable Conformance)
- Be particularly careful using retroactive conformance for types that are part of your system's public API (SRC: src-56 §Retroactive Sendable Conformance).

#### Sendable Reference Types

- For a checked `Sendable` conformance, a class:
  - Must be `final`
  - Cannot inherit from another class other than `NSObject`
  - Cannot have any non-isolated mutable properties
  (SRC: src-56 §Sendable Reference Types)
- "A reference type that conforms to `Sendable` is sometimes a sign that a value type would be preferable. But there are circumstances where reference semantics need to be preserved, or where compatibility with a mixed Swift/Objective-C code base is required." (SRC: src-56 §Sendable Reference Types)

#### Using Composition

- "You do not need to select one single technique for making a reference type `Sendable.` One type can use many techniques internally." (SRC: src-56 §Using Composition)
- Example combines `nonisolated(unsafe)` with manual queue synchronization for one property and `@MainActor` actor isolation for another (SRC: src-56 §Using Composition).

### Non-Isolated Initialization

- Actor-isolated types can present a problem when initialized in a non-isolated context, frequently in default value expressions or property initializers (SRC: src-56 §Non-Isolated Initialization).
- Error produced: "main actor-isolated default value in a nonisolated context" (SRC: src-56 §Non-Isolated Initialization).
- Fix: make the `init` `nonisolated` so it can be called from any isolation domain; the compiler still guarantees that any isolated state remains accessible only from `MainActor` (SRC: src-56 §Non-Isolated Initialization).
- All `Sendable` properties can still be safely accessed in a `nonisolated init`; non-Sendable properties cannot be accessed there but can still be initialized via default expressions (SRC: src-56 §Non-Isolated Initialization).

### Non-Isolated Deinitialization

- Calling actor-isolated methods from a deinit produces: "call to actor-isolated instance method 'stopNotifications()' in a synchronous nonisolated context" (SRC: src-56 §Non-Isolated Deinitialization).
- "The thread that executes a deinitializer has never been guaranteed and Swift's data isolation is now just surfacing that fact." (SRC: src-56 §Non-Isolated Deinitialization)
- Fix: use an unstructured `Task` to first capture and then operate on the isolated values; "it is _critical_ to ensure you do not capture `self`, even implicitly." (SRC: src-56 §Non-Isolated Deinitialization)

## Code examples

```swift
// From src-56 §Sendable Types
var supportedStyleCount = 42
```

```
// From src-56 §Sendable Types
1 | var supportedStyleCount = 42
  |              |- error: global variable 'supportedStyleCount' is not concurrency-safe because it is non-isolated global shared mutable state
  |              |- note: convert 'supportedStyleCount' to a 'let' constant to make the shared state immutable
  |              |- note: restrict 'supportedStyleCount' to the main actor if it will only be accessed from the main thread
  |              |- note: unsafely mark 'supportedStyleCount' as concurrency-safe if all accesses are protected by an external synchronization mechanism
2 |
```

```swift
// From src-56 §Sendable Types
@MainActor
func printSupportedStyles() {
    print("Supported styles: ", supportedStyleCount)
}

func addNewStyle() {
    let style = Style()

    supportedStyleCount += 1

    storeStyle(style)
}
```

```swift
// From src-56 §Sendable Types — fix: isolate to a global actor
@MainActor
var supportedStyleCount = 42
```

```swift
// From src-56 §Sendable Types — fix: make immutable
let supportedStyleCount = 42
```

```swift
// From src-56 §Sendable Types — fix: computed property returning constant
var supportedStyleCount: Int {
    42
}
```

```swift
// From src-56 §Sendable Types — fix: nonisolated(unsafe) with external synchronization
/// This value is only ever accessed while holding `styleLock`.
nonisolated(unsafe) var supportedStyleCount = 42
```

```swift
// From src-56 §Non-Sendable Types
class WindowStyler {
    var background: ColorComponents

    static let defaultStyler = WindowStyler()
}
```

```swift
// From src-56 §Non-Sendable Types
func resetDefaultStyle() {
    WindowStyler.defaultStyler.background = ColorComponents(red: 1.0, green: 1.0, blue: 1.0)
}

@MainActor
class StyleStore {
    var stylers: [WindowStyler]

    func hasDefaultBackground() -> Bool {
        stylers.contains { $0.background == WindowStyler.defaultStyler.background }
    }
}
```

```swift
// From src-56 §Under-Specified Protocol
protocol Styler {
    func applyStyle()
}

@MainActor
class WindowStyler: Styler {
    func applyStyle() {
        // access main-actor-isolated state
    }
}
```

```
// From src-56 §Under-Specified Protocol
 5 | @MainActor
 6 | class WindowStyler: Styler {
 7 |     func applyStyle() {
   |          |- error: main actor-isolated instance method 'applyStyle()' cannot be used to satisfy nonisolated protocol requirement
   |          `- note: add 'nonisolated' to 'applyStyle()' to make this instance method not isolated to the actor
 8 |         // access main-actor-isolated state
 9 |     }
```

```swift
// From src-56 §Under-Specified Protocol — protocol not yet updated
protocol Styler {
    func applyStyle()
}

@MainActor
class WindowStyler: Styler {
}
```

```swift
// From src-56 §Adding Isolation — entire protocol
@MainActor
protocol Styler {
    func applyStyle()
}

// per-requirement
protocol Styler {
    @MainActor
    func applyStyle()
}
```

```swift
// From src-56 §Adding Isolation — staging with @preconcurrency
@preconcurrency @MainActor
protocol Styler {
    func applyStyle()
}
```

```swift
// From src-56 §Asynchronous Requirements
protocol Styler {
    func applyStyle() async
}
```

```swift
// From src-56 §Asynchronous Requirements
@MainActor
class WindowStyler: Styler {
    // matches, even though it is synchronous and actor-isolated
    func applyStyle() {
    }
}
```

```swift
// From src-56 §Preconcurrency Conformance
@MainActor
class WindowStyler: @preconcurrency Styler {
    func applyStyle() {
        // implementation body
    }
}
```

```swift
// From src-56 §Non-Isolated
@MainActor
class WindowStyler: Styler {
    nonisolated func applyStyle() {
        // perhaps this implementation doesn't involve
        // other MainActor-isolated state
    }
}
```

```swift
// From src-56 §Conformance by Proxy
class UIStyler {
}

protocol Styler: UIStyler {
    func applyStyle()
}

// actors cannot have class-based inheritance
actor WindowStyler: Styler {
}
```

```swift
// From src-56 §Conformance by Proxy — intermediate type
// class with necessary superclass
class CustomWindowStyle: UIStyler {
}

// now, the conformance is possible
extension CustomWindowStyle: Styler {
    func applyStyle() {
    }
}
```

```swift
// From src-56 §Implicitly-Sendable Types
public struct ColorComponents {
    public let red: Float
    public let green: Float
    public let blue: Float
}

@MainActor
func applyBackground(_ color: ColorComponents) {
}

func updateStyle(backgroundColor: ColorComponents) async {
    await applyBackground(backgroundColor)
}
```

```
// From src-56 §Implicitly-Sendable Types
 6 | 
 7 | func updateStyle(backgroundColor: ColorComponents) async {
 8 |     await applyBackground(backgroundColor)
   |           |- error: sending 'backgroundColor' risks causing data races
   |           `- note: sending task-isolated 'backgroundColor' to main actor-isolated global function 'applyBackground' risks causing data races between main actor-isolated and task-isolated uses
 9 | }
10 | 
```

```swift
// From src-56 §Implicitly-Sendable Types — fix
public struct ColorComponents: Sendable {
    // ...
}
```

```swift
// From src-56 §Preconcurrency Import
// ColorComponents defined here
@preconcurrency import UnmigratedModule

func updateStyle(backgroundColor: ColorComponents) async {
    // crossing an isolation domain here
    await applyBackground(backgroundColor)
}
```

```swift
// From src-56 §Latent Isolation — before
@MainActor
func applyBackground(_ color: ColorComponents) {
}

func updateStyle(backgroundColor: ColorComponents) async {
    await applyBackground(backgroundColor)
}
```

```swift
// From src-56 §Latent Isolation — after (apply MainActor to remove the boundary)
@MainActor
func updateStyle(backgroundColor: ColorComponents) async {
    applyBackground(backgroundColor)
}
```

```swift
// From src-56 §Computed Value
func updateStyle(backgroundColorProvider: @Sendable () -> ColorComponents) async {
    await applyBackground(using: backgroundColorProvider)
}
```

```swift
// From src-56 §Sending Argument
func updateStyle(backgroundColor: sending ColorComponents) async {
    // this boundary crossing can now be proven safe in all cases
    await applyBackground(backgroundColor)
}
```

```swift
// From src-56 §Global Isolation
@MainActor
public struct ColorComponents {
    // ...
}
```

```swift
// From src-56 §Actors
actor Style {
    private var background: ColorComponents
}
```

```swift
// From src-56 §Actors — moving non-Sendable data and operations into the actor
actor Style {
    private var background: ColorComponents

    func applyBackground(_ color: ColorComponents) {
        // make use of non-Sendable data here
    }
}
```

```swift
// From src-56 §Manual Synchronization
class Style: @unchecked Sendable {
    private var background: ColorComponents
    private let queue: DispatchQueue
}
```

```swift
// From src-56 §Retroactive Sendable Conformance
extension ColorComponents: @retroactive @unchecked Sendable {
}
```

```swift
// From src-56 §Sendable Reference Types
public struct ColorComponents: Sendable {
    // ...
}

final class Style: Sendable {
    private let background: ColorComponents
}
```

```swift
// From src-56 §Using Composition
final class Style: Sendable {
    private nonisolated(unsafe) var background: ColorComponents
    private let queue: DispatchQueue

    @MainActor
    private var foreground: ColorComponents
}
```

```swift
// From src-56 §Non-Isolated Initialization
@MainActor
class WindowStyler {
    init() {
    }
}

struct Stylers {
    static let window = WindowStyler()
}
```

```
// From src-56 §Non-Isolated Initialization
 7 | 
 8 | struct Stylers {
 9 |     static let window = WindowStyler()
   |                `- error: main actor-isolated default value in a nonisolated context
10 | }
11 | 
```

```swift
// From src-56 §Non-Isolated Initialization — fix: nonisolated init
@MainActor
class WindowStyler {
    private var viewStyler = ViewStyler()
    private var primaryStyleName: String

    nonisolated init(name: String) {
        self.primaryStyleName = name
        // type is fully-initialized here
    }
}
```

```swift
// From src-56 §Non-Isolated Deinitialization
actor BackgroundStyler {
    // another actor-isolated type
    private let store = StyleStore()

    deinit {
        // this is non-isolated
        store.stopNotifications()
    }
}
```

```
// From src-56 §Non-Isolated Deinitialization
error: call to actor-isolated instance method 'stopNotifications()' in a synchronous nonisolated context
 5 |     deinit {
 6 |         // this is non-isolated
 7 |         store.stopNotifications()
   |               `- error: call to actor-isolated instance method 'stopNotifications()' in a synchronous nonisolated context
 8 |     }
 9 | }
```

```swift
// From src-56 §Non-Isolated Deinitialization — fix: unstructured Task capturing isolated value (not self)
actor BackgroundStyler {
    // another actor-isolated type
    private let store = StyleStore()

    deinit {
        // no actor isolation here, so none will be inherited by the task
        Task { [store] in
            await store.stopNotifications()
        }
    }
}
```

## Caveats and pitfalls

- "Only use `nonisolated(unsafe)` when you are carefully guarding all access to the variable with an external synchronization mechanism such as a lock or dispatch queue."
  (SRC: src-56 §Sendable Types)
- "Even when trivial, adding `Sendable` conformance should always be done with care. Remember that `Sendable` is a guarantee of thread-safety and removing the conformance is an API-breaking change."
  (SRC: src-56 §Implicitly-Sendable Types)
- "Changing a method to be asynchronous can have a significant impact at every call site. In addition to an async context, both the parameters and return values may need to cross isolation boundaries. Together, these could require significant structural changes to address."
  (SRC: src-56 §Asynchronous Requirements)
- "Either way, changing the isolation of a protocol can affect the isolation of conforming types and it can impose restrictions on generic code using the protocol."
  (SRC: src-56 §Adding Isolation)
- "However, this solution will require some structural changes to `WindowStyler` that could spill out to dependent code as well."
  (SRC: src-56 §Conformance by Proxy)
- "As a general rule, if a type isn't already thread-safe, attempting to make it `Sendable` should not be your first approach. It is often easier to try other techniques first, falling back to manual synchronization only when truly necessary."
  (SRC: src-56 §Manual Synchronization)
- "Types that use manual synchronization can come with conditions or exceptions to their safety that may not completely match the semantics of `Sendable`. Further, you should be _particularly_ careful about using this technique for types that are part of your system's public API."
  (SRC: src-56 §Retroactive Sendable Conformance)
- "When using this technique, it is _critical_ to ensure you do not capture `self`, even implicitly."
  (SRC: src-56 §Non-Isolated Deinitialization)
- "**Never** extend the life-time of `self` from within `deinit`. Doing so will crash at runtime."
  (SRC: src-56 §Non-Isolated Deinitialization)

## Related claims worth verifying

- Source links to [Dynamic Isolation][] in `IncrementalAdoption` for more on incremental adoption and dynamic isolation, but does not define those mechanisms here (SRC: src-56 §Preconcurrency Conformance). Likely needs another source.
- Source mentions `@preconcurrency` annotations and links to `LibraryEvolution#Preconcurrency-annotations` but does not fully define the mechanism (SRC: src-56 §Adding Isolation). Likely needs another source.
- Source references SE-0364 for retroactive conformance details but does not include those details (SRC: src-56 §Retroactive Sendable Conformance). Likely needs another source.
- Source mentions example packages `Globals.swift`, `ConformanceMismatches.swift`, and `Boundaries.swift` for hands-on experimentation but does not include their full contents (SRC: src-56 §Unsafe Global and Static Variables; §Protocol Conformance Isolation Mismatch; §Crossing Isolation Boundaries). Likely needs another source if full examples are needed.
