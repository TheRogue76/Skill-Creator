---
id: src-9
url: https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/swift6mode/
title: Enabling The Swift 6 Language Mode
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "To enable data race safety checking for a Swift project, use the Swift 6 language mode."
> (SRC: src-9 §Enable data-race safety checking)

> "By default, Swift 6 enables full data race safety checking."
> (SRC: src-9 §Enable data-race safety checking)

- The Swift 6 language mode is the mechanism for turning on full data-race safety checking; alternatively, data-race safety checks can be enabled as warnings on a Swift 5 (or earlier) project on a module-by-module basis (SRC: src-9 §Enable data-race safety checking as warnings).

## Behaviors and patterns

- A `Package.swift` file that uses `swift-tools-version` of `6.0` enables the Swift 6 language mode for all targets (SRC: src-9 §Swift 6 mode with Swift packages).
- The language mode for the package as a whole can be set using the `swiftLanguageModes` property of `Package` (SRC: src-9 §Swift 6 mode with Swift packages).
- The language mode can be changed on a per-target basis using the `swiftLanguageMode` build setting (SRC: src-9 §Swift 6 mode with Swift packages).
- If a package needs to continue supporting earlier Swift toolchain versions and you want to use per-target `swiftLanguageMode`, you must create a version-specific manifest for pre-6 toolchains (e.g., `Package@swift-5.9.swift`) (SRC: src-9 §Swift 6 mode with Swift packages).
- To use Swift 6 language mode when available while continuing to support older modes with a single `Package.swift`, specify `swiftLanguageVersions: [.version("6"), .v5]` to support pre-6.0 swift-tools-version (SRC: src-9 §Swift 6 mode with Swift packages).
- The `-swift-version 6` flag can be passed in a Swift package manager command-line invocation using the `-Xswiftc` flag (SRC: src-9 §Swift 6 mode with command-line invocations).
- To enable Swift 6 language mode when running `swift` or `swiftc` directly at the command line, pass `-swift-version 6` (SRC: src-9 §Swift 6 mode with command-line invocations).
- In Xcode, the language mode is controlled by setting the "Swift Language Version" build setting to "6" (SRC: src-9 §Swift 6 mode with Xcode).
- The `SWIFT_VERSION` build setting can be set to `6` in an xcconfig file (SRC: src-9 §Setting XCConfig).
- With a Swift target or package in a Swift 5 language mode or earlier, you can address data-race safety issues on a module-by-module basis by enabling the compiler's actor isolation and `Sendable` checking as warnings to assess progress before turning on the Swift 6 language mode (SRC: src-9 §Enable data-race safety checking as warnings).
- Complete data-race safety checking can be enabled as warnings using the `-strict-concurrency` compiler flag (SRC: src-9 §Enable data-race safety checking as warnings).
- For Swift 5.9 or Swift 5.10 tools, enable complete concurrency checking for a target via `SwiftSetting.enableExperimentalFeature("StrictConcurrency")` in the Swift settings for the given target (SRC: src-9 §Checking with Swift packages).
- For Swift 6.0 tools or later, use `SwiftSetting.enableUpcomingFeature("StrictConcurrency")` in the Swift settings for a pre-Swift 6 language mode target (SRC: src-9 §Checking with Swift packages).
- Targets that adopt the Swift 6 language mode have complete checking enabled unconditionally and do not require any settings changes (SRC: src-9 §Checking with Swift packages).
- To enable complete concurrency checking when running `swift` or `swiftc` directly at the command line, pass `-strict-concurrency=complete` (SRC: src-9 §Checking with command-line invocations).
- `-strict-concurrency=complete` can be passed in a Swift package manager command-line invocation using the `-Xswiftc` flag, which is useful to gauge the amount of concurrency warnings before adding the flag permanently in the package manifest (SRC: src-9 §Checking with command-line invocations).
- To enable complete concurrency checking in an Xcode project, set the "Strict Concurrency Checking" setting to "Complete" in the Xcode build settings (SRC: src-9 §Checking with Xcode).
- Alternatively, `SWIFT_STRICT_CONCURRENCY` can be set to `complete` in an xcconfig file (SRC: src-9 §Setting XCConfig).

## Code examples

```swift
// From src-9 §Swift 6 mode with Swift packages
// swift-tools-version: 6.0

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        // Uses the default tools language mode (6)
        .target(
            name: "FullyMigrated",
        ),
        // Still requires 5
        .target(
            name: "NotQuiteReadyYet",
            swiftSettings: [
                .swiftLanguageMode(.v5)
            ]
        )
    ]
)
```

```swift
// From src-9 §Swift 6 mode with Swift packages
// Version-specific manifest Package@swift-5.9.swift for pre-6 toolchains
// swift-tools-version: 5.9

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(
            name: "FullyMigrated",
        ),
        .target(
            name: "NotQuiteReadyYet",
        )
    ]
)
```

```swift
// From src-9 §Swift 6 mode with Swift packages
// Companion Package.swift for Swift toolchains 6.0+
// swift-tools-version: 6.0

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        // Uses the default tools language mode (6)
        .target(
            name: "FullyMigrated",
        ),
        // Still requires 5
        .target(
            name: "NotQuiteReadyYet",
            swiftSettings: [
                .swiftLanguageMode(.v5)
            ]
        )
    ]
)
```

```swift
// From src-9 §Swift 6 mode with Swift packages
// Single Package.swift that opts into Swift 6 when available
// swift-tools-version: 5.9

let package = Package(
    name: "MyPackage",
    products: [
        // ...
    ],
    targets: [
        .target(
            name: "FullyMigrated",
        ),
    ],
    // `swiftLanguageVersions` and `.version("6")` to support pre 6.0 swift-tools-version.
    swiftLanguageVersions: [.version("6"), .v5]
)
```

```
// From src-9 §Swift 6 mode with command-line invocations
~ swift build -Xswiftc -swift-version -Xswiftc 6
~ swift test -Xswiftc -swift-version -Xswiftc 6
```

```
// From src-9 §Swift 6 mode with command-line invocations
~ swift -swift-version 6 main.swift
```

```
// From src-9 §Setting XCConfig (Swift 6 mode with Xcode)
// In a Settings.xcconfig

SWIFT_VERSION = 6;
```

```swift
// From src-9 §Checking with Swift packages
// Swift 5.9 / 5.10 tools — enable complete checking via experimental feature
.target(
  name: "MyTarget",
  swiftSettings: [
    .enableExperimentalFeature("StrictConcurrency")
  ]
)
```

```swift
// From src-9 §Checking with Swift packages
// Swift 6.0+ tools — enable complete checking via upcoming feature on pre-Swift-6 target
.target(
  name: "MyTarget",
  swiftSettings: [
    .enableUpcomingFeature("StrictConcurrency")
  ]
)
```

```
// From src-9 §Checking with command-line invocations
~ swift -strict-concurrency=complete main.swift
```

```
// From src-9 §Checking with command-line invocations
~ swift build -Xswiftc -strict-concurrency=complete
~ swift test -Xswiftc -strict-concurrency=complete
```

```
// From src-9 §Setting XCConfig (Checking with Xcode)
// In a Settings.xcconfig

SWIFT_STRICT_CONCURRENCY = complete;
```
