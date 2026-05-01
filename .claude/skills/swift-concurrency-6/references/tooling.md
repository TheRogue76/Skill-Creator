# Tooling

`Package.swift`, compiler flags, Xcode build settings, and debugging/profiling support for Swift concurrency and Swift 6 strict concurrency.

## Package.swift configuration

A `Package.swift` file that uses `swift-tools-version` of `6.0` enables the Swift 6 language mode for all targets. The language mode for the package as a whole can be set using the `swiftLanguageModes` property of `Package`. The language mode can be changed on a per-target basis using the `swiftLanguageMode` build setting. To use Swift 6 language mode when available while continuing to support older modes with a single `Package.swift`, specify `swiftLanguageVersions: [.version("6"), .v5]` to support pre-6.0 swift-tools-version. If a package needs to continue supporting earlier Swift toolchain versions and you want to use per-target `swiftLanguageMode`, you must create a version-specific manifest for pre-6 toolchains (e.g., `Package@swift-5.9.swift`).

A `SwiftSetting.defaultIsolation` method on `SwiftSetting` is provided to specify default actor isolation per target in a Swift package manifest. The only valid values for the `globalActor` argument are `MainActor.self` and `nil`; `nil` corresponds to `nonisolated`. When no `.defaultIsolation` setting is specified, the default isolation within the module is `nonisolated`.

## Compiler flags

The `-default-isolation` flag controls the default actor isolation for all code in the module; only valid arguments are `MainActor` and `nonisolated`. Compiler flag `-default-isolation MainActor` sets the default isolation for a module/target to the main actor. The `-disable-dynamic-actor-isolation` compiler flag suppresses all runtime enforcement of dynamic actor isolation for a module. "This flag should be used with caution. Disabling these runtime checks will permit data isolation violations." The `-strict-concurrency=complete` compiler flag enables complete concurrency checking as warnings.

## Xcode build settings

In Xcode, the language mode is controlled by setting the "Swift Language Version" build setting to "6". The build setting that controls default isolation is named "Default Actor Isolation"; it is found in Xcode's build settings. The build setting key for approachable concurrency is `SWIFT_APPROACHABLE_CONCURRENCY`. Approachable Concurrency defaults to `No` as of Xcode 26 Beta 2. New Xcode 26 projects enable two new features by default: global actor isolation set to `MainActor.self`, and Approachable Concurrency. In an xcconfig file, `SWIFT_VERSION = 6;` enables Swift 6 mode and `SWIFT_STRICT_CONCURRENCY = complete;` enables complete strict concurrency.

## Debugging and profiling

LLDB now follows execution into asynchronous functions as you step through code running in a Swift task, even if that requires switching between threads. The debugger understands Swift's task-centric model and can show which task is executing. New debugger commands like `swift task info` provide info about the currently executing task such as its priority and child tasks. "Named tasks: Assign human-readable names when creating tasks, which are surfaced in the task context in debugging and profiling tools." `Task.init()` and `Task.detached()` accept an optional `name` parameter; `addTask()` and `addTaskUnlessCancelled()` for task groups also accept a name. Instruments 14 introduces a Swift Concurrency template that captures and visualizes concurrency activity in your app to locate problems and improve performance. Top-level Swift Tasks instrument statistics: Running Tasks (executing simultaneously), Alive Tasks (present at a given time), and Total Tasks (cumulative tasks created).
