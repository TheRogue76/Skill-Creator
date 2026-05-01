---
id: src-42
url: https://www.avanderlee.com/concurrency/preconcurrency-checking-swift/
title: "@preconcurrency: Incremental migration to concurrency checking"
author: Antoine van der Lee
accessed: 2026-05-01
type: article
status: complete
transcript_url: null
---

## Key concepts

> "The @preconcurrency attribute is part of the tools that help you incrementally migrate to strict concurrency checking."
> (SRC: src-42 §What is the @preconcurrency attribute?)

> "Like @unchecked Sendable, the @preconcurrency attribute helps you silence concurrency-related warnings without implementing Sendable conformance."
> (SRC: src-42 §What is the @preconcurrency attribute?)

- `@preconcurrency` is enabled by SE-0337, which makes incremental migration to strict concurrency checking possible (SRC: src-42 §intro).
- The attribute is applied before an `import` to suppress concurrency-related warnings from a 3rd-party module (SRC: src-42 §What is the @preconcurrency attribute?).

## Behaviors and patterns

- Async/await was originally introduced alongside non-structured asynchronous code that was mainly written using closures, and projects must now be prepared for strict concurrency checks done by the compiler on the road to Swift 6 (SRC: src-42 §intro).
- The Xcode compiler recognizes 3rd-party modules that are not in your control — libraries you can't easily migrate to work with Swift Concurrency — and will emit a warning suggesting `@preconcurrency` (SRC: src-42 §What is the @preconcurrency attribute?).
- The compiler-suggested warning text is: "Add '@preconcurrency' to suppress 'Sendable'-related warnings from module '<some module>'" (SRC: src-42 §What is the @preconcurrency attribute?).
- After applying `@preconcurrency` to an import, the compiler will no longer trigger warnings related to code from that specific library (SRC: src-42 §What is the @preconcurrency attribute?).
- Without `@preconcurrency`, missing Sendable conformance in a non-thread-safe library will surface as warnings such as: "Capture of 'highlight' with non-sendable type 'SWHighlight?' in a `@Sendable` closure" (SRC: src-42 §The risks of using @preconcurrency).
- After `@preconcurrency` is applied, those Sendable-related warnings are no longer triggered, so the developer takes ownership of ensuring thread-safe code (SRC: src-42 §The risks of using @preconcurrency).
- A recommended alternative to `@preconcurrency` is updating the dependency to a newer version that supports concurrency (SRC: src-42 §The risks of using @preconcurrency).
- Importing libraries with `@preconcurrency` by default is discouraged — only use it where there is an actual concurrency warning to suppress (SRC: src-42 §Should I import all 3rd party libraries using @preconcurrency?).
- The compiler warns when `@preconcurrency` is unnecessary, e.g. "'@preconcurrency' attribute on module 'Alamofire' is unused" (SRC: src-42 §Should I import all 3rd party libraries using @preconcurrency?).
- Keeping warnings visible (rather than blanket-suppressing them) lets developers revisit the code when a fix from the 3rd-party maintainer becomes available (SRC: src-42 §Should I import all 3rd party libraries using @preconcurrency?).
- Once a library maintainer adds support for concurrency, the developer can remove the `@preconcurrency` attribute and check whether new warnings appear that need fixing (SRC: src-42 §Revisiting pre-concurrency imports regularly).
- Under Swift 6, any Sendable-related failures involving a module will no longer suggest the `@preconcurrency` import and will instead result in errors (SRC: src-42 §Revisiting pre-concurrency imports regularly).

## Code examples

```swift
// From src-42 §What is the @preconcurrency attribute?
@preconcurrency import Auth0
```

## Caveats and pitfalls

- "While adding the attribute and getting rid of many warnings is easy, it's essential to understand the risks you take."
  (SRC: src-42 §What is the @preconcurrency attribute?)
- "You are taking ownership of ensuring thread-safe code."
  (SRC: src-42 §The risks of using @preconcurrency)
- "Suppressing the warnings can feel like a great solution today, but it will also hide possibly vulnerable code in your project."
  (SRC: src-42 §Should I import all 3rd party libraries using @preconcurrency?)
- "If you decide to use the @preconcurrency import, planning a revisit of your code is essential."
  (SRC: src-42 §Revisiting pre-concurrency imports regularly)
- "Any `Sendable`-related failures involving that module will no longer suggest the @preconcurrency import and will result in errors once using Swift 6."
  (SRC: src-42 §Revisiting pre-concurrency imports regularly)
- "The @preconcurrency attribute works excellently to temporarily suppress warnings for libraries that are out of your control. It's essential to be aware of the risks it brings since you'll no longer get Sendable-related warnings."
  (SRC: src-42 §Conclusion)

## Related claims worth verifying

- Article references SE-0337 as the proposal enabling incremental migration but does not detail its full mechanics (SRC: src-42 §intro). Likely needs another source.
- Article mentions `@unchecked Sendable` as a comparable warning-silencing tool but does not define it here (SRC: src-42 §What is the @preconcurrency attribute?). Likely needs another source.
