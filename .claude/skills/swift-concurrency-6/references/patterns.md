# Patterns and best practices

Recommended approaches for Swift concurrency, plus an incremental migration playbook from Swift 5 through Swift 6 to Swift 6.2 approachable concurrency.

## Table of contents

- [Patterns](#patterns)
- [Migration playbook](#migration-playbook)
  - [Stage 1 — Strict concurrency checking under Swift 5](#stage-1--strict-concurrency-checking-under-swift-5)
  - [Stage 2 — Switch to Swift 6 language mode](#stage-2--switch-to-swift-6-language-mode)
  - [Migration ordering](#migration-ordering)
  - [Stage 3 — Enable Swift 6.2 approachability features](#stage-3--enable-swift-62-approachability-features)
  - [Migration: bridging unmigrated code](#migration-bridging-unmigrated-code)

## Patterns

- **Quote canonical Sendable definition before reasoning about thread safety.** A `Sendable` type is one whose values can be shared across arbitrary concurrent contexts without introducing a risk of data races.

- **Prefer structured concurrency over unstructured tasks.** "Whenever possible, prefer structured Tasks. The benefits of structured concurrency discussed later do not always apply to unstructured tasks." Structured concurrency is simpler, supports automatic cancellation, and encourages static isolation requirements.

- **Move expensive work off the main actor.** Code on the Main Actor must finish quickly; long work should be moved off into a normal Actor or a detached task, with only small UI-update units remaining on the Main Actor. Excessive state on the main actor creates contention: many tasks hopping to the main thread can add up to UI glitches even if individual operations are quick.

- **Use `@MainActor` to enforce main-thread invariants.** Annotate a function with `@MainActor` so the compiler won't let it be called from anywhere other than on the main thread; the assertion can be removed. Limitations of asserts: you might forget them; you can't assert on access to stored properties without lots of boilerplate; better to let the compiler enforce these rules.

- **Encapsulate state mutation in synchronous actor methods.** Design well for reentrancy: perform mutation of actor state within synchronous code, ideally within a synchronous function so all state changes are well-encapsulated; restore consistency before an `await`. Synchronous code in an actor provides a critical section, whereas an `await` interrupts a critical section.

- **Prefer non-Sendable first design for models.** Model classes used with the UI should likely start on the main actor; if they later need background work, make them `nonisolated` but probably not Sendable. Keeping model classes non-Sendable prevents concurrent modification; making a class Sendable usually requires low-level synchronization like a lock. Reference types are usually not appropriate to mark `Sendable`; value types possibly or probably are.

- **Decision order for resolving a data race.** "(1) ask whether the mutable state needs to be shared at all — often you can avoid sharing it; (2) if it must be shared, extract what you need into a value type that is safe to send; (3) only if neither works, isolate the state to an actor such as `MainActor`".

- **Bridge completion handlers via continuations.** Wrap a completion-handler-based call inside `withCheckedThrowingContinuation` and call `continuation.resume(...)` with the result inside the completion handler. "Always use the withCheckedContinuation API for continuations unless performance is absolutely critical. Checked continuations automatically detect misuse and flag an error."

- **Use `@preconcurrency` only for genuinely needed warnings.** Importing libraries with `@preconcurrency` by default is discouraged — only use it where there is an actual concurrency warning to suppress. Once a library maintainer adds support for concurrency, the developer can remove the `@preconcurrency` attribute.

- **Make the smallest unit of work `@concurrent`.** The recommended pattern is to make the smallest unit of work `@concurrent` (e.g. only the `decode` step) to avoid introducing concurrency where it isn't needed. When a function is already `await`ing a network call, the suspension already frees the calling actor, so adding `@concurrent` is unnecessary.

- **Recommended app architecture.** Views/view-controllers on the main actor; other program logic separated using other actors for shared state and tasks for independent work, shuttling between them as needed. For an entire back-end class, instead of putting everything on the main actor, change the class itself to be an actor — leaves the main thread free for UI work.

- **Capture values in closure capture lists for Sendable closures.** Pattern to fix the "@MainActor property in a sendable closure" error: copy the needed value into the closure's capture list (e.g. capture a `Bool` like `pulse`) so you send a sendable copy instead of `self`. Often it's better to avoid the problem by not having mutable variables in the first place — change `var` to `let` by setting the value once.

- **Bound concurrency in dynamic task groups.** Pattern: create up to max concurrent tasks; once max is running, wait for one to finish; if the stop condition isn't met, create a new task to keep making progress.

- **Profile before adopting concurrency.** "The optimizations you make with Swift concurrency should always be based on data from analysis tools, such as the time profiler instrument. If you can make your code more efficient without introducing concurrency, you should always do that first." Only adopt Swift concurrency where the cost of introducing concurrency outweighs the cost of managing it.

- **Prefer awaiting main-actor work over `MainActor.run`.** `MainActor.run` is rarely the right solution; prefer letting Swift concurrency's static tools (e.g. `await doMainActorStuff()` directly) prevent misuse and keep code simpler.

- **Prefer a `@concurrent` async function over `Task.detached`.** Recommended alternative to `Task.detached`: define the work as a `@concurrent` async function and call it with a plain `Task { await ... }` from the isolated context.

- **Configure Swift 6.2 settings for app modules.** Recommended build settings: enable Approachable Concurrency for all projects; for UI-interacting modules also set default actor isolation to 'main actor'.

## Migration playbook

The official migration overview describes incremental migration: enable strict concurrency for Swift 5 projects, demonstrate Swift 6 mode enablement, present strategies to resolve common problems, and provide techniques for incremental adoption. The migration strategy has three key steps: select a module, enable stricter checking with Swift 5, and address warnings. The migration process is inherently iterative — even a single change in one module can have a large impact on the state of the project as a whole. The guiding principle when investigating warnings is to "express what is true now — resist the urge to refactor your code to address issues".

### Stage 1 — Strict concurrency checking under Swift 5

You can start using new features from Swift 6, like strict concurrency checking, before upgrading your project to the Swift 6 language mode. To enable new language features, open build settings, choose Swift Compiler - Upcoming Features, then select Yes next to the features you want to adopt. As you prepare to upgrade to the Swift 6 language version, you can increase the level of concurrency checking by changing the Strict Concurrency Checking build setting from Minimal to Complete. For Swift 5.9 or Swift 5.10 tools, enable complete concurrency checking for a target via `SwiftSetting.enableExperimentalFeature("StrictConcurrency")` in the Swift settings for the given target. For Swift 6.0 tools or later, use `SwiftSetting.enableUpcomingFeature("StrictConcurrency")` in the Swift settings for a pre-Swift 6 language mode target. Start by enabling a single upcoming concurrency feature so you can focus on one specific type of problem at a time. Upcoming concurrency feature flags can be enabled independently and in any order. After addressing issues uncovered by upcoming feature flags, the next step is to enable data race safety for the module, which turns on all of the compiler's remaining data isolation checks.

### Stage 2 — Switch to Swift 6 language mode

To upgrade your project to the Swift 6 language mode, open build settings and choose Swift Compiler - Language > Swift Language Version. A `Package.swift` file that uses `swift-tools-version` of `6.0` enables the Swift 6 language mode for all targets. The language mode for the package as a whole can be set using the `swiftLanguageModes` property of `Package`. The language mode can be changed on a per-target basis using the `swiftLanguageMode` build setting. The `-swift-version 6` flag can be passed in a Swift package manager command-line invocation using the `-Xswiftc` flag. To enable Swift 6 language mode when running `swift` or `swiftc` directly at the command line, pass `-swift-version 6`. In Xcode, the language mode is controlled by setting the "Swift Language Version" build setting to "6". The `SWIFT_VERSION` build setting can be set to `6` in an xcconfig file.

For Swift packages, set `swift-tools-version` to 6.0 in `Package.swift` to enable Swift 6 language mode for all targets. Individual targets can stay on an older Swift version using `.swiftLanguageMode(.v5)` in `swiftSettings`. After updating the language version, prior `swiftSettings` for upcoming features or strict concurrency can be removed because they are enabled by default. Migration steps for both Xcode projects and Swift Packages: (1) determine isolated part, (2) enable upcoming Swift 6 features one by one, (3) increase strict concurrency checking from minimal to targeted to complete, (4) change language mode to Swift 6.

### Migration ordering

If your app is organized into multiple modules, you can migrate your code one module at a time. It's usually easier to migrate the app first, and then migrate the modules it depends on. It can be easier to start with the outer-most root module in a project, which by definition is not a dependency of any other module — changes there can only have local effects. Recommended migration approach: do not perform Sendable / MainActor audits up front — let the compiler diagnostics guide you to places that need fixing, like a pair programmer. Migration step-by-step process per target: (1) enable complete concurrency checking, (2) resolve all warnings, (3) enable Swift 6 mode (locks in changes, prevents regressions), (4) move to next target, (5) optionally do whole-app refactoring after enabling everywhere. Start enabling complete checking on the UI layer (top-down): UI uses APIs like SwiftUI/UIKit guaranteed to run on the main thread. Networking layers can be a good starting point for strict concurrency adoption since they enable async/await further up the stack.

You don't have to fix all reported data races at once; you can fix some, switch back to Swift 5 language mode or minimal concurrency checking, and continue fixing the remaining data races later. You don't have to eliminate all warnings to move on — sometimes very minor changes can have a significant impact, and you can always return to a module once one of its dependencies has been updated.

### Stage 3 — Enable Swift 6.2 approachability features

Some of the Swift 6.2 language changes are opt-in because they require changes in your project to adopt. All approachable-concurrency language changes can be found and enabled under the *Swift Compiler - Concurrency* section of Xcode build settings; they can also be enabled in a Swift package manifest using the `SwiftSettings` API. Migration tooling helps identify code patterns that will no longer compile or change behavior when an upcoming feature is enabled, surfacing them as warnings; migration tooling provides fix-its to update code automatically to preserve its existing behavior under upcoming features. Swift 6.2 includes migration tooling to help make the necessary code changes automatically.

For SwiftPM packages, the mechanism for default isolation uses a new `SwiftSetting` called `defaultIsolation`; passing `MainActor.self` makes the compiler assume a `@MainActor` default; passing `nil` (or omitting it) preserves the current `nonisolated` default. The package's Swift tools version must be set to 6.2 to make the `defaultIsolation` setting available. Newly created Swift Packages default to the Swift 6.2 toolchain and Swift 6 language mode, which means most approachable concurrency features are on by default; only `NonisolatedNonsendingByDefault` and `InferIsolatedConformances` need to be enabled manually via `swiftSettings`. For SPM Packages, a newly created package does not have its `defaultIsolation` flag set, so a new SPM Package will not isolate code to the MainActor by default. A newly created SPM Package also won't have Approachable Concurrency turned on, and won't have `NonIsolatedNonSendingByDefault` turned on by default.

### Migration: bridging unmigrated code

Dynamic isolation can be essential for interfacing a Swift 6 component with another that has not yet been updated, even within the same module. The `MainActor` type has a `run` method to manually switch isolation in an asynchronous context. "The `assumeIsolated` method is synchronous and exists to recover isolation information from runtime back into the type-system by preventing execution if the assumption was incorrect." `assumeIsolated` tells Swift that code is already running on a particular actor; it does not start a new task. `assumeIsolated` traps and stops the program if the function is ever called from somewhere other than the asserted actor — better than a race that could corrupt user data. Internal-Only Isolation: keep static `@MainActor` annotations on stored properties internally and use `MainActor.assumeIsolated` inside methods to localize changes within a type. Internal-only isolation should be used only as a temporary solution and only when other options are exhausted. Modules can be migrated in a way that improves their APIs for Swift 6 without breaking existing clients via `@preconcurrency`.

For protocol-conformance isolation mismatch, four solutions are available. Solution 1 (dynamic isolation): mark `==` as `nonisolated` to match the protocol, then wrap the body in `MainActor.assumeIsolated { ... }`. Solution 2 (preconcurrency conformance, Swift 6.0+): write `extension ImageModel: @preconcurrency Equatable { ... }`. Solution 3 (isolated conformance, Swift 6.2+): write `extension ImageModel: @MainActor Equatable { ... }` to constrain the conformance to a particular global actor. Solution 4 (implicit isolated conformance): with `InferIsolatedConformances` enabled, just write `extension ImageModel: Equatable { ... }` on a `@MainActor` type. Solution 5 (no isolation at all): mark the type itself `nonisolated`.
