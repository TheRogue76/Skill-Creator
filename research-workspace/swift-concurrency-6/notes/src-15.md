---
id: src-15
url: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0466-control-default-actor-isolation.md
title: "SE-0466: Control default actor isolation inference"
author: null
accessed: 2026-05-01
type: official-docs
status: complete
transcript_url: null
---

## Key concepts

> "This proposal introduces a new compiler setting for inferring `@MainActor` isolation by default within the module to mitigate false-positive data-race safety errors in sequential code."
> (SRC: src-15 §Introduction)

- Status: Implemented (Swift 6.2); part of the "Improving the approachability of data-race safety" vision (SRC: src-15 §Introduction).
- Authors: Holly Borla and Doug Gregor; Review Manager: Steve Canon (SRC: src-15 §Introduction).

## Motivation

- A lot of code is effectively "single-threaded"; most executables (apps, command-line tools, scripts) start running on the main actor and stay there unless some part of the code does something concurrent like creating a `Task` (SRC: src-15 §Motivation).
- If there isn't any use of concurrency, the entire program runs sequentially and there is no risk of data races, so every concurrency diagnostic is necessarily a false positive (SRC: src-15 §Motivation).
- The easiest and best way to model single-threaded code is with a global actor; everything on a global actor runs sequentially, and code not isolated to that actor cannot access its data (SRC: src-15 §Motivation).
- All programs start running on the global actor `MainActor`, and if everything in the program is isolated to the main actor, there shouldn't be any concurrency errors (SRC: src-15 §Motivation).
- Writing a single-threaded program is "surprisingly difficult under the Swift 6 language mode" because Swift 6 defaults to a presumption of concurrency: if a function or type is not annotated or inferred to be isolated, it is treated as non-isolated, meaning it can be used concurrently (SRC: src-15 §Motivation).
- This default often leads to conflicts with single-threaded code, producing false-positive diagnostics in cases such as: global and static variables; conformances of main-actor-isolated types to non-isolated protocols; class deinitializers; overrides of non-isolated superclass methods in a main-actor-isolated subclass; and calls to main-actor-isolated functions from the platform SDK (SRC: src-15 §Motivation).

## Proposed solution

- Code can opt in to being "single-threaded" by default, on a module-by-module basis (SRC: src-15 §Proposed solution).
- A new `-default-isolation` compiler flag specifies the default isolation within the module, and a corresponding `SwiftSetting` method specifies the default isolation per target within a Swift package (SRC: src-15 §Proposed solution).
- The change makes unannotated code in the module implicitly isolated to `@MainActor` rather than non-isolated; code imported from other modules is unaffected by the current module's choice of default (SRC: src-15 §Proposed solution).
- When the programmer wants concurrency, they can request it explicitly by marking a function or type as `nonisolated` (usable on any declaration as of SE-0449), or define it in a module that doesn't default to main-actor isolation (SRC: src-15 §Proposed solution).

## Behaviors and patterns

### `-default-isolation` compiler flag

- The `-default-isolation` flag controls the default actor isolation for all code in the module (SRC: src-15 §`-default-isolation` compiler flag).
- The only valid arguments are `MainActor` and `nonisolated` (SRC: src-15 §`-default-isolation` compiler flag).
- It is an error to specify both `-default-isolation MainActor` and `-default-isolation nonisolated` (SRC: src-15 §`-default-isolation` compiler flag).
- If no `-default-isolation` flag is specified, the default isolation for the module is `nonisolated` (SRC: src-15 §`-default-isolation` compiler flag).

### `SwiftSetting.defaultIsolation` method

- A `SwiftSetting.defaultIsolation` method on `SwiftSetting` is provided to specify default actor isolation per target in a Swift package manifest (SRC: src-15 §`SwiftSetting.defaultIsolation` method).
- The only valid values for the `globalActor` argument are `MainActor.self` and `nil`; `nil` corresponds to `nonisolated` (SRC: src-15 §`SwiftSetting.defaultIsolation` method).
- `.defaultIsolation(nil)` defaults to `nonisolated` within the module (SRC: src-15 §`SwiftSetting.defaultIsolation` method).
- When no `.defaultIsolation` setting is specified, the default isolation within the module is `nonisolated` (SRC: src-15 §`SwiftSetting.defaultIsolation` method).

### Default actor isolation inference (semantic effects)

- When the default actor isolation is specified as `MainActor`, declarations are inferred to be `@MainActor`-isolated by default (SRC: src-15 §Default actor isolation inference).
- Default isolation does NOT apply to declarations with explicit actor isolation (SRC: src-15 §Default actor isolation inference).
- Default isolation does NOT apply to declarations with inferred actor isolation from a superclass, overridden method, protocol conformance, or member propagation (SRC: src-15 §Default actor isolation inference).
- Default isolation does NOT apply to all declarations inside an `actor` type, including static variables, methods, initializers, and deinitializers (SRC: src-15 §Default actor isolation inference).
- Default isolation does NOT apply to declarations that cannot have global actor isolation, including typealiases, import statements, enum cases, and individual accessors (SRC: src-15 §Default actor isolation inference).
- Default isolation does NOT apply to declarations whose primary definition directly conforms to a protocol that inherits `SendableMetatype` (SRC: src-15 §Default actor isolation inference).
- Default isolation does NOT apply to declarations that are types nested within a nonisolated type (SRC: src-15 §Default actor isolation inference).

### Closures

- The proposal does NOT change the default isolation inference rules for closures (SRC: src-15 §Default actor isolation inference).
- Non-Sendable closures and closures passed to `Task.init` already have the same isolation as the enclosing context by default (SRC: src-15 §Default actor isolation inference).
- When specifying `MainActor` isolation by default in a module, non-`@Sendable` closures and `Task.init` closures will have inferred `@MainActor` isolation when the default `@MainActor` inference rules apply to the enclosing context (SRC: src-15 §Default actor isolation inference).

## Code examples

```swift
// From src-15 §Default actor isolation inference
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

  // nonisolated
  deinit { ... }

  // nonisolated
  static let shared = MyActor()
}

@MyActor
protocol P {}

// @MyActor
struct S: P {
  // @MyActor
  func f() { ... }
}

nonisolated protocol Q: Sendable { }

// nonisolated
struct S2: Q {
  // nonisolated
  struct Inner { }

  // @MyActor
  struct IsolatedInner: P
}

// @MainActor
struct S3 { }

extension S3: Q { }
```

```swift
// From src-15 §`SwiftSetting.defaultIsolation` method
extension SwiftSetting {
  @available(_PackageDescription, introduced: 6.2)
  public static func defaultIsolation(
    _ globalActor: MainActor.Type?,
    _ condition: BuildSettingCondition? = nil
  ) -> SwiftSetting
}
```

```swift
// From src-15 §Default actor isolation inference
// Built with -default-isolation MainActor

// @MainActor
func f() {
  Task { // @MainActor in
    ...
  }

  Task.detached { // nonisolated in
    ...
  }
}

nonisolated func g() {
  Task { // nonisolated in
    ...
  }
}
```

```swift
// From src-15 §Alternative to `SendableMetatype` for suppressing main-actor inference
struct S: Codable {
  var a: Int

  // error if CodingKeys is inferred to `@MainActor`. The conformance cannot be main-actor-isolated, and
  // the requirements of the (nonisolated) CodingKey cannot be satisfied by main-actor-isolated members of
  // CodingKeys.
  enum CodingKeys: CodingKey {
    case a
  }
}
```

## Caveats and pitfalls

- "Changing the default actor isolation for a given module or source file is a source incompatible change." The default isolation will remain the same for existing projects unless they explicitly opt into `@MainActor` inference by default via `-default-isolation MainActor` or `defaultIsolation(MainActor.self)` in a package manifest (SRC: src-15 §Source compatibility).
- This proposal does not change the adoption implications of adding `@MainActor` to a declaration that was previously `nonisolated` and vice versa (SRC: src-15 §Implications on adoption).
- "MainActor isolation is the wrong default for many kinds of modules, including libraries that offer APIs that can be used from any isolation domain, and highly-concurrent server applications" (SRC: src-15 §Infer `MainActor` by default as an upcoming feature).
- The standard library's `CodingKey` protocol inherits `Sendable` (which inherits `SendableMetatype`), so a typical `CodingKeys` enum conformance will fail to compile under default main actor isolation if not handled by the `SendableMetatype` rule; `Transferable` and uses of key paths in the `@Model` macro have similar issues (SRC: src-15 §Alternative to `SendableMetatype` for suppressing main-actor inference).

## Related claims worth verifying

- `nonisolated` "can be used on any declaration as of SE-0449" — referenced in passing (SRC: src-15 §Proposed solution). Likely needs SE-0449 as a separate source.
- `SendableMetatype` is "introduced in SE-0470" and indicates when a type (but not necessarily its instances) can cross isolation domains — referenced but not fully defined here (SRC: src-15 §Alternative to `SendableMetatype` for suppressing main-actor inference). Likely needs SE-0470 as a separate source.
- Interaction with `@concurrent` and `nonisolated(nonsending)` is NOT discussed in this proposal; the document does not mention these features by name (SRC: src-15 §Detailed design). Likely needs another source (e.g., SE-0461 / approachable-concurrency vision).
- Amendment review change: "Disable `@MainActor` inference when type conforms to a `SendableMetatype` protocol" (SRC: src-15 §Revision history).
- The proposal deliberately scopes default-isolation values to `MainActor` and `nonisolated`; supporting custom global actors is listed under Alternatives Considered, not Future Directions, because defaulting to a different global actor "does not help improve progressive disclosure for concurrency" (SRC: src-15 §Use an enum for the package manifest API).
- Per-file build settings (including default actor isolation) are noted as a possible future direction via a `#pragma`-like compiler directive, pitched separately as `compilerSettings` (SRC: src-15 §Specify build settings per file).
