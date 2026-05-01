---
id: src-58
url: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0337-support-incremental-migration-to-concurrency-checking.md
title: "SE-0337: Incremental Migration to Concurrency Checking"
author: null
accessed: 2026-05-01
type: paper
status: complete
transcript_url: null
---

## Key concepts

> "Strict concurrency checking: Missing `Sendable` conformances or global-actor annotations are diagnosed. In Swift 6, these will generally be errors; in Swift 5 mode and with nominal declarations visible via `@preconcurrency import` (defined below), these diagnostics will be warnings."
> (SRC: src-58 §Concurrency checking modes)

> "Minimal concurrency checking: Missing `Sendable` conformances or global-actor annotations are diagnosed as warnings; on nominal declarations, `@preconcurrency` (defined below) has special effects in this mode which suppress many diagnostics."
> (SRC: src-58 §Concurrency checking modes)

- Status: Implemented (Swift 5.6); Upcoming Feature Flag `StrictConcurrency` implemented in Swift 6.0 and enabled in Swift 6 language mode (SRC: src-58 §Header).
- Authors: Doug Gregor and Becca Royal-Gordon (SRC: src-58 §Header).
- A type's `Sendable` conformance status is one of three: **Explicitly `Sendable`**, **Explicitly non-`Sendable`**, or **Implicitly non-`Sendable`** (SRC: src-58 §Sendable conformance status).
- "Explicitly `Sendable`" — actually conforms to `Sendable`, via explicit declaration or inferred per SE-0302 rules (SRC: src-58 §Sendable conformance status).
- "Explicitly non-`Sendable`" — a `Sendable` conformance has been declared but is unavailable or has unsatisfied constraints, *or* the type was declared in a scope that uses Strict concurrency checking (SRC: src-58 §Sendable conformance status).
- "Implicitly non-`Sendable`" — no `Sendable` conformance has been declared on this type at all (SRC: src-58 §Sendable conformance status).
- If a module is compiled with Swift 6 mode or `-warn-concurrency`, all of its types are either explicitly `Sendable` or explicitly non-`Sendable` (SRC: src-58 §Sendable conformance status [2]).

## Motivation (verbatim)

> "Swift Concurrency seeks to provide a mechanism for isolating state in concurrent programs to eliminate data races. The primary mechanism is `Sendable` checking. APIs which send data across task or actor boundaries require their inputs to conform to the `Sendable` protocol; types which are safe to send declare conformance, and the compiler checks that these types only contain `Sendable` types, unless the type's author explicitly indicates that the type is implemented so that it uses any un-`Sendable` contents safely."
> (SRC: src-58 §Motivation)

> "This would all be well and good if we were writing Swift 1, a brand-new language which did not need to interoperate with any existing code. Instead, we are writing Swift 6, a new version of an existing language with millions of lines of existing libraries and deep interoperation with C and Objective-C. None of this code specifies any of its concurrency behavior in a way that `Sendable` checking can understand, but until it can be updated, we still want to use it from Swift."
> (SRC: src-58 §Motivation)

- Swift 5.5 introduced `Sendable` (SE-0302) and global actors (SE-0316), but does not fully enforce `Sendable` nor all uses of the main actor because interacting with non-updated modules was found "too onerous" (SRC: src-58 §Introduction).
- Adding retroactive concurrency annotations to libraries would cause source breaks: e.g., marking a method `@MainActor` blocks projects that haven't adopted concurrency from calling it even when they use it correctly, because the project lacks annotations to "prove to the compiler" the call runs on the main actor (SRC: src-58 §Adding retroactive concurrency annotations to libraries).
- Some annotation changes can also cause ABI breaks: `@Sendable` on function types and `Sendable` constraints on generic parameters are incorporated into mangled function names, even though `Sendable` conformances otherwise have no impact on calling convention (SRC: src-58 §Adding retroactive concurrency annotations to libraries).
- Need: (1) a "compatibility mode" for pre-concurrency code importing post-concurrency modules; (2) a way to mark declarations as needing special treatment in this compatibility mode because their signatures were changed for concurrency (SRC: src-58 §Adding retroactive concurrency annotations to libraries).
- It is not realistic for each module to wait until all its libraries are updated before adopting `Sendable` checking; modules need a way to work around incomplete annotations in their imports (SRC: src-58 §Adopting Sendable checking before the modules you use have been updated).
- When a library finally adds annotations and reveals a client's mistaken assumption, Swift should not continue to suppress the diagnostic, but also should not prevent rebuild — so it should emit a *warning*, not an error, since the bug is not a regression (SRC: src-58 §Adopting Sendable checking before the modules you use have been updated).
- Need: (1) a mechanism to silence diagnostics about missing concurrency annotations for a particular declaration or module; (2) rules causing those diagnostics to return as warnings (not errors) once annotations are added (SRC: src-58 §Adopting Sendable checking before the modules you use have been updated).

## Behaviors and patterns

### Proposed adoption workflow

- Step 1: Enable concurrency checking by adopting concurrency features (`async/await` or actors), enabling Swift 6 mode, or adding the `-warn-concurrency` flag — this surfaces new errors/warnings for concurrency-constraint violations (SRC: src-58 §Proposed solution).
- Step 2: Start solving those problems; if related to types from another module, a fix-it suggests using `@preconcurrency import` to silence warnings (SRC: src-58 §Proposed solution).
- Step 3: Integrate changes into the larger build (SRC: src-58 §Proposed solution).
- Step 4: When a module you import is updated to add `Sendable` conformances/annotations and your code violates new constraints, you'll see warnings telling you about latent concurrency bugs — correct them (SRC: src-58 §Proposed solution).
- Step 5: Once fixed (or if there were none), a warning indicates the `@preconcurrency import` is unnecessary; remove it. After removal, `Sendable`-checking failures involving that module won't suggest `@preconcurrency import`, and in Swift 6 mode they will be errors that prevent building (SRC: src-58 §Proposed solution).

### Concurrency checking modes — top-level scope

- Top-level scope concurrency mode is **Strict** when: the module is compiled in Swift 6 mode or later, OR the `-warn-concurrency` flag is used with an earlier language mode, OR the file being parsed is a module interface (SRC: src-58 §Concurrency checking modes).
- Top-level scope is **Minimal** otherwise (SRC: src-58 §Concurrency checking modes).
- Imported C declarations belong to a scope with Minimal concurrency checking (SRC: src-58 §Concurrency checking modes).

### Concurrency checking modes — child scope

- A child scope is **Strict** if the parent's mode is Minimal AND any of the following is true of the child (SRC: src-58 §Concurrency checking modes):
  - It is a closure with an explicit global actor attribute (SRC: src-58 §Concurrency checking modes).
  - It is a closure or autoclosure whose type is `async` or `@Sendable` — note that the parent being in Minimal mode may affect whether the closure's type is inferred to be `@Sendable` (SRC: src-58 §Concurrency checking modes).
  - It is a declaration with an explicit `nonisolated` or global actor attribute (SRC: src-58 §Concurrency checking modes).
  - It is a function, method, initializer, accessor, variable, or subscript marked `async` or `@Sendable` (SRC: src-58 §Concurrency checking modes).
  - It is an `actor` declaration (SRC: src-58 §Concurrency checking modes).
- Otherwise the child scope's mode is the same as the parent's (SRC: src-58 §Concurrency checking modes).
- Implementation note: the logic for child scope mode is in `swift::contextRequiresStrictConcurrencyChecking()` (SRC: src-58 §Concurrency checking modes).

### Recovery behavior (when an error is downgraded or suppressed)

- The compiler recovers, in order of preference, by behaving as though: a nominal type that does not conform to `Sendable` does; or a function type with `@Sendable` or a global actor attribute doesn't have it (SRC: src-58 §Recovery behavior).

### `@preconcurrency` on nominal declarations — semantics

- `@preconcurrency` on a nominal declaration indicates the declaration existed before the module fully adopted concurrency, so the compiler should avoid source/ABI breaks (SRC: src-58 §@preconcurrency attribute on nominal declarations).
- Applicable to `enum`, enum `case`, `struct`, `class`, `actor`, `protocol`, `var`, `let`, `subscript`, `init`, or `func` declarations (SRC: src-58 §@preconcurrency attribute on nominal declarations).
- When a nominal declaration uses `@preconcurrency`:
  - Its name is mangled as though it does not use any of the listed concurrency features (`@Sendable`/global actor on function types, `Sendable` constraints on generics, global actor on declarations) (SRC: src-58 §@preconcurrency attribute on nominal declarations).
  - At use sites whose enclosing scope uses Minimal concurrency checking, the compiler suppresses any diagnostics about mismatches in these traits (SRC: src-58 §@preconcurrency attribute on nominal declarations).
  - The ABI checker removes any use of these features when it produces its digests (SRC: src-58 §@preconcurrency attribute on nominal declarations).
- Objective-C declarations are always imported as though they were annotated with `@preconcurrency` (SRC: src-58 §@preconcurrency attribute on nominal declarations).
- A type can be made explicitly non-`Sendable` by creating an unavailable conformance to `Sendable`; such a conformance suppresses the implicit conformance (SRC: src-58 §Sendable conformance status).

### `@preconcurrency` on `Sendable`-inheriting protocols

- Some existing protocols (e.g., `Error`, `CodingKey`) describe types that should all be `Sendable`; updating them to inherit `Sendable` would break existing conforming types (SRC: src-58 §@preconcurrency on Sendable protocols).
- SE-0302 introduced a bespoke rule for `Error`: errors about types that get `Sendable` via `Error` are downgraded to warnings in Swift < 6 (SRC: src-58 §@preconcurrency on Sendable protocols).
- This proposal generalizes that rule: it applies to every protocol annotated with `@preconcurrency` that inherits from `Sendable`. The standard library uses `@preconcurrency protocol Error: Sendable` and `@preconcurrency protocol CodingKey: Sendable` (SRC: src-58 §@preconcurrency on Sendable protocols).

### `@preconcurrency` on `import` declarations — semantics

- `@preconcurrency` on `import` reduces the strength of some concurrency-checking violations caused by types imported from that module; useful for importing modules not yet updated with concurrency annotations (SRC: src-58 §@preconcurrency attribute on import declarations).
- The compiler will tell you when all of the types you need to be `Sendable` have been annotated; it serves as a temporary escape hatch keeping the project compiling until mistaken assumptions are fixed (SRC: src-58 §@preconcurrency attribute on import declarations).
- Rules in effect when an import is marked `@preconcurrency`:
  - If an **implicitly non-`Sendable`** type is used where a `Sendable` type is needed AND the type is visible through a `@preconcurrency import`: the diagnostic is suppressed prior to Swift 6, or emitted as a warning in Swift 6 and later (SRC: src-58 §@preconcurrency attribute on import declarations).
  - If an **implicitly non-`Sendable`** type is used where `Sendable` is needed AND it is NOT visible through `@preconcurrency import`: the diagnostic is emitted normally, but a separate diagnostic recommends using `@preconcurrency import` to work around the issue (SRC: src-58 §@preconcurrency attribute on import declarations).
  - If an **explicitly non-`Sendable`** type is used where `Sendable` is needed AND it is visible through `@preconcurrency import`: a warning is emitted instead of an error, even in Swift 6 (SRC: src-58 §@preconcurrency attribute on import declarations).
  - If an **explicitly non-`Sendable`** type is used where `Sendable` is needed AND it is NOT visible through `@preconcurrency import`: the diagnostic is emitted normally (SRC: src-58 §@preconcurrency attribute on import declarations).
  - If the `@preconcurrency` attribute is unused, a warning is emitted recommending it be removed (SRC: src-58 §@preconcurrency attribute on import declarations).
- "Unused" is intentionally not defined more specifically because the proposal is not sure it can be refined enough to e.g. recommend removing one of a pair of `@preconcurrency` imports that both import an affected type (SRC: src-58 §@preconcurrency attribute on import declarations [3]).

### `-warn-concurrency` flag

- The `-warn-concurrency` flag diagnoses missing `Sendable` conformances and other concurrency violations as warnings in older language versions (SRC: src-58 §Proposed solution).
- Adding `-warn-concurrency` in an earlier language mode puts the top-level scope in Strict concurrency checking mode (SRC: src-58 §Concurrency checking modes).
- The flag is one of the ways to "Enable concurrency checking" in step 1 of the adoption workflow (SRC: src-58 §Proposed solution).

### Downgrading errors to warnings during migration

- In Swift 6, all code is checked completely for missing `Sendable` conformances and other concurrency violations, with mistakes generally diagnosed as errors. The `-warn-concurrency` flag diagnoses these as warnings in older language versions (SRC: src-58 §Proposed solution).
- In Strict mode + Swift 5 mode + nominal declarations visible via `@preconcurrency import`, diagnostics are warnings rather than errors (SRC: src-58 §Concurrency checking modes).
- For explicitly non-`Sendable` types reached via `@preconcurrency import`, even in Swift 6 a warning (not error) is emitted — preserving forward progress when a dependency adds annotations that reveal latent bugs (SRC: src-58 §@preconcurrency attribute on import declarations).
- Module interfaces use Strict concurrency checking mode where concurrency diagnostics are warnings, giving them "wiggle room" to tolerate missing conformances; compiling a module interface silences warnings by default (SRC: src-58 §Effect on API resilience).

## Code examples

```swift
// From src-58 §@preconcurrency attribute on nominal declarations
@MainActor func doSomethingThenFollowUp(_ body: @Sendable () -> Void) {
  // do something
  Task.detached {
    // do something else
    body()
  }
}
```

```swift
// From src-58 §@preconcurrency attribute on nominal declarations
class MyButton {
  var clickedCount = 0
  
  func onClicked() { // always called on the main thread by the system
    doSomethingThenFollowUp { // ERROR: cannot call @MainActor function outside the main actor
      clickedCount += 1 // ERROR: captured 'self' with non-Sendable type `MyButton` in @Sendable closure
    }
  }
}
```

```swift
// From src-58 §@preconcurrency attribute on nominal declarations
// Visibility of `doSomethingThenFollowUp`'s type differs by mode after @preconcurrency is applied
func minimal() {
  let fn = doSomethingThenFollowUp // type is (( )-> Void) -> Void
}

func strict() async {
  let fn = doSomethingThenFollowUp // type is @MainActor (@Sendable ( )-> Void) -> Void
}
```

```swift
// From src-58 §Sendable conformance status
@available(*, unavailable)
extension Point: Sendable { }
```

```swift
// From src-58 §@preconcurrency on Sendable protocols
protocol Error: /* newly added */ Sendable { ... }

class MutableStorage {
  var counter: Int
}
struct ProblematicError: Error {
  var storage: MutableStorage // error: Sendable struct ProblematicError has non-Sendable stored property of type MutableStorage
}
```

```swift
// From src-58 §@preconcurrency on Sendable protocols
@preconcurrency protocol Error: Sendable { ... }
@preconcurrency protocol CodingKey: Sendable { ... }
```

## Caveats and pitfalls

- "Because all Objective-C declarations are implicitly `@preconcurrency`, there is no way to force concurrency APIs to be checked in Minimal-mode code, even if they are new enough that there should be no violating uses. We think this limitation is acceptable to simplify the process of auditing large, existing Objective-C libraries."
  (SRC: src-58 §Objective-C and @preconcurrency)
- By itself, `@preconcurrency` does not change the ABI of a declaration; however, applying it to declarations that have *already* adopted one of the affected features creates an ABI break. Adding those features at the same time as or after `@preconcurrency` does not break ABI (SRC: src-58 §Effect on ABI stability).
- `@preconcurrency`'s tactic of disabling `Sendable` conformance errors is compatible with current ABI because `Sendable` was designed not to emit additional metadata, witness tables, or affect calling convention — it only affects name mangling (SRC: src-58 §Effect on ABI stability).
- `@preconcurrency` on nominal declarations needs to be printed into module interfaces; it is a feature for evolving APIs in ways that would otherwise break resilience (SRC: src-58 §Effect on API resilience).
- `@preconcurrency` on `import` statements does NOT need to be printed into module interfaces (SRC: src-58 §Effect on API resilience).

## Alternatives considered

- A "concurrency epoch" — auto-applying `@preconcurrency` to APIs available before a cutoff version — was considered but rejected because: (1) only useful for Darwin-exclusive modules; (2) only useful for modules version-locked with Swift or a Darwin OS — package-ecosystem modules would have little use; (3) version numbers may be insufficiently granular (an API added early in a cycle then updated for concurrency later might mistakenly auto-get `@preconcurrency`) (SRC: src-58 §A "concurrency epoch").
- Since you only need to add `@preconcurrency` to declarations you are explicitly editing, the proposal concludes a concurrency epoch is "not worth the trouble" (SRC: src-58 §A "concurrency epoch").

## Related claims worth verifying

- Exact behavior of `Sendable` inference rules referenced from SE-0302 (SRC: src-58 §Sendable conformance status). Likely needs SE-0302 directly.
- The full enumeration of features `-strict-concurrency=` accepts (off/minimal/targeted/complete) — this proposal references `-warn-concurrency` and the `StrictConcurrency` upcoming feature flag, but does not enumerate the `-strict-concurrency=<level>` driver flag levels (off/minimal/targeted/complete) as separate values (SRC: src-58 §Header; §Proposed solution). Likely needs another source (compiler docs / later proposal).
- Definition of "module interface" parsing rules and why they default to Strict mode (SRC: src-58 §Concurrency checking modes; §Effect on API resilience). Likely needs Swift module-interface documentation.
