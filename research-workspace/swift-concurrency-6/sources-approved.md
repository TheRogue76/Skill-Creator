# Sources for approval

Tick `[x]` to keep a source. Leave `[ ]` to drop. Add new URLs at the bottom under `## Manual additions` (one per line, optionally with ` — <title>` after the URL).

When you're done, reply **continue** in the chat. The researcher will run `parse_approval.py` to produce `sources-final.json`.

---

## Official documentation

- [x] **src-1** — Concurrency | Apple Developer Documentation
  - URL: https://developer.apple.com/documentation/swift/concurrency
  - Author: n/a
  - Published: n/a
  - Why: Swift concurrency uses async and await to make functions non-blocking, allowing other work to run while waiting for data like network requests; in Swift's concurrency model, there is a global actor called the main actor that coordinates all operations on the main thread.
  - Auth required: no

- [x] **src-2** — Updating an App to Use Swift Concurrency | Apple Developer Documentation
  - URL: https://developer.apple.com/documentation/swift/updating_an_app_to_use_swift_concurrency
  - Author: n/a
  - Published: n/a
  - Why: A guide on updating apps to use Swift concurrency by refactoring code to take advantage of asynchronous functions.
  - Auth required: no

- [x] **src-3** — Adopting strict concurrency in Swift 6 apps | Apple Developer Documentation
  - URL: https://developer.apple.com/documentation/swift/adoptingswift6
  - Author: n/a
  - Published: n/a
  - Why: Enable strict concurrency checking to find data races at compile time - Adopting Swift 6 strict concurrency documentation.
  - Auth required: no

- [x] **src-4** — Sendable | Apple Developer Documentation
  - URL: https://developer.apple.com/documentation/swift/sendable
  - Author: n/a
  - Published: n/a
  - Why: The Sendable protocol defines a thread-safe type whose values can be shared across arbitrary concurrent contexts without introducing a risk of data races.
  - Auth required: no

- [x] **src-5** — Task | Apple Developer Documentation
  - URL: https://developer.apple.com/documentation/swift/task
  - Author: n/a
  - Published: n/a
  - Why: A unit of asynchronous work — Task documentation in Apple Developer Documentation.
  - Auth required: no

- [x] **src-6** — Concurrency - Documentation | Swift.org
  - URL: https://docs.swift.org/swift-book/documentation/the-swift-programming-language/concurrency/
  - Author: n/a
  - Published: n/a
  - Why: The official Concurrency chapter from The Swift Programming Language book on docs.swift.org, covering Swift's concurrency features as part of the official language guide.
  - Auth required: no

- [x] **src-7** — Migrating to Swift 6 | Documentation
  - URL: https://www.swift.org/migration/documentation/migrationguide/
  - Author: n/a
  - Published: n/a
  - Why: The official 'Migrating to Swift 6' documentation is available at swift.org/migration/documentation/migrationguide/.
  - Auth required: no

- [x] **src-8** — Migration Strategy | Documentation
  - URL: https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/migrationstrategy/
  - Author: n/a
  - Published: n/a
  - Why: Specific Migration Topics — Migration Strategy guide for Swift 6 concurrency migration.
  - Auth required: no

- [x] **src-9** — Enabling The Swift 6 Language Mode | Documentation
  - URL: https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/swift6mode/
  - Author: n/a
  - Published: n/a
  - Why: Specific Migration Topics — Enabling The Swift 6 Language Mode guide on swift.org.
  - Auth required: no

- [x] **src-10** — Incremental Adoption | Documentation
  - URL: https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/incrementaladoption/
  - Author: n/a
  - Published: n/a
  - Why: Specific Migration Topics — Incremental Adoption guide on swift.org for Swift 6 concurrency migration.
  - Auth required: no

- [x] **src-11** — Swift 6.2 Released | Swift.org
  - URL: https://www.swift.org/blog/swift-6.2-released/
  - Author: n/a
  - Published: n/a
  - Why: Swift 6.2 includes migration tooling to help identify source incompatibility through warnings and automate code changes with fix-its to update your code and preserve its existing behavior.
  - Auth required: no

- [x] **src-12** — Announcing Swift 6 | Swift.org
  - URL: https://www.swift.org/blog/announcing-swift-6/
  - Author: n/a
  - Published: n/a
  - Why: Swift.org announcement post for Swift 6, the release that introduced the Swift 6 language mode and complete data-race safety.
  - Auth required: no

- [x] **src-13** — swift-evolution/visions/approachable-concurrency.md at main · swiftlang/swift-evolution
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/visions/approachable-concurrency.md
  - Author: n/a
  - Published: n/a
  - Why: Swift's built-in support for concurrency has three goals: extend memory safety guarantees to low-level data races, maintain progressive disclosure for non-concurrent code, and make basic use of concurrency simple and easy.
  - Auth required: no

- [x] **src-14** — swift-evolution/proposals/0461-async-function-isolation.md at main · swiftlang/swift-evolution
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0461-async-function-isolation.md
  - Author: n/a
  - Published: n/a
  - Why: SE-0461 enables nonisolated asynchronous functions to execute on the calling actor when the NonisolatedNonsendingByDefault feature is enabled, or when explicitly opted-into using the nonisolated(nonsending) keywords.
  - Auth required: no

- [x] **src-15** — swift-evolution/proposals/0466-control-default-actor-isolation.md at main · swiftlang/swift-evolution
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0466-control-default-actor-isolation.md
  - Author: n/a
  - Published: n/a
  - Why: Default Actor Isolation is a new Swift compiler setting that alters the default behavior of concurrency isolation; instead of assuming no isolation, it now assumes that your code should run on the @MainActor unless you say otherwise.
  - Auth required: no

## Videos / talks

- [x] **src-16** — Meet async/await in Swift
  - URL: https://developer.apple.com/videos/play/wwdc2021/10132/
  - Author: n/a
  - Published: 2021-06-08
  - Why: Swift now supports asynchronous functions through async/await, a pattern that makes your code easier to read and understand.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2021/10132/

- [x] **src-17** — Explore structured concurrency in Swift
  - URL: https://developer.apple.com/videos/play/wwdc2021/10134/
  - Author: n/a
  - Published: 2021-06-09
  - Why: Swift 5.5 introduces structured concurrency. The session covers different kinds of concurrent tasks, how to create groups of tasks, and how to cancel tasks in progress.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2021/10134/

- [x] **src-18** — Protect mutable state with Swift actors
  - URL: https://developer.apple.com/videos/play/wwdc2021/10133/
  - Author: n/a
  - Published: 2021-06-09
  - Why: Actors are a synchronization mechanism for shared mutable state where an actor has its own isolated state, and the only way to access that state is by going through the actor.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2021/10133/

- [x] **src-19** — Swift concurrency: Behind the scenes
  - URL: https://developer.apple.com/videos/play/wwdc2021/10254/
  - Author: n/a
  - Published: 2021-06-10
  - Why: Dive into the details of Swift concurrency and discover how Swift provides greater safety from data races and thread explosion while simultaneously improving performance, exploring how Swift tasks differ from Grand Central Dispatch and how the new cooperative threading model works.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2021/10254/

- [x] **src-20** — Swift concurrency: Update a sample app
  - URL: https://developer.apple.com/videos/play/wwdc2021/10194/
  - Author: n/a
  - Published: 2021-06-10
  - Why: Follow along as an existing sample app is updated with async/await, actors, and continuations.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2021/10194/

- [x] **src-21** — Eliminate data races using Swift Concurrency
  - URL: https://developer.apple.com/videos/play/wwdc2022/110351/
  - Author: n/a
  - Published: 2022-06-08
  - Why: Explore one of the core concepts in Swift concurrency: isolation of tasks and actors.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2022/110351/

- [x] **src-22** — Visualize and optimize Swift concurrency
  - URL: https://developer.apple.com/videos/play/wwdc2022/110350/
  - Author: n/a
  - Published: 2022-06-08
  - Why: Learn how you can optimize your app with the Swift Concurrency template in Instruments and discuss common performance issues and how to use Instruments to find and resolve these problems.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2022/110350/

- [x] **src-23** — Beyond the basics of structured concurrency
  - URL: https://developer.apple.com/videos/play/wwdc2023/10170/
  - Author: n/a
  - Published: 2023-06-07
  - Why: Explore how structured concurrency can help your apps manage automatic task cancellation, task priority propagation, and useful task-local value patterns, and learn how to manage resources in your app with useful patterns and the latest task group APIs.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2023/10170/

- [x] **src-24** — Migrate your app to Swift 6
  - URL: https://developer.apple.com/videos/play/wwdc2024/10169/
  - Author: n/a
  - Published: 2024-06-12
  - Why: The session demonstrates Swift 6 migration in action by updating an existing sample app, showing how to migrate incrementally module by module and how the compiler helps identify code at risk of data races.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2024/10169/

- [x] **src-25** — Embracing Swift concurrency
  - URL: https://developer.apple.com/videos/play/wwdc2025/268/
  - Author: n/a
  - Published: 2025-06-09
  - Why: Learn the core Swift concurrency concepts, as concurrency helps you improve app responsiveness and performance.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2025/268/

- [x] **src-26** — Code-along: Elevate an app with Swift concurrency
  - URL: https://developer.apple.com/videos/play/wwdc2025/270/
  - Author: n/a
  - Published: 2025-06-09
  - Why: Optimize your app's user experience with Swift concurrency by updating an existing sample app, starting with a main-actor app and then gradually introducing asynchronous code as needed.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2025/270/

- [x] **src-27** — Explore concurrency in SwiftUI
  - URL: https://developer.apple.com/videos/play/wwdc2025/266/
  - Author: n/a
  - Published: 2025-06-09
  - Why: Discover how SwiftUI leverages Swift concurrency to build safe and responsive apps, exploring how SwiftUI uses the main actor by default and offloads work to other actors, and learn how to interpret concurrency annotations and manage async tasks with SwiftUI's event loop.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2025/266/

- [x] **src-28** — What's new in Swift
  - URL: https://developer.apple.com/videos/play/wwdc2025/245/
  - Author: n/a
  - Published: 2025-06-09
  - Why: Updates to concurrency make asynchronous and concurrent code easier to write correctly; covers Swift 6.2 approachable concurrency feature flags and new language features.
  - Auth required: no
  - Transcript: https://developer.apple.com/videos/play/wwdc2025/245/

- [x] **src-29** — How To Approach Approachable Concurrency - Matt Massicotte
  - URL: https://www.youtube.com/watch?v=eqeDPIK2Msc
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Recorded at ServerSide.swift conference in London in 2025; covers approachable concurrency in Swift 6.2.
  - Auth required: no

- [x] **src-30** — Swift Connection 2025 - Matt Massicotte - How to Build Approachable Concurrency
  - URL: https://www.youtube.com/watch?v=yyEWFcHRykA
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Swift Connection 2025 conference talk on building approachable concurrency in Swift 6.2.
  - Auth required: no

## Articles / blog posts

- [x] **src-31** — Plotting a Path to a Package Ecosystem without Data Race Errors
  - URL: https://www.swift.org/blog/ready-for-swift-6/
  - Author: n/a
  - Published: n/a
  - Why: Swift.org blog post on the ecosystem plan for getting packages ready for Swift 6 strict concurrency and eliminating data-race errors.
  - Auth required: no

- [x] **src-32** — What is Approachable Concurrency in Xcode 26?
  - URL: https://www.donnywals.com/what-is-approachable-concurrency-in-xcode-26/
  - Author: Donny Wals
  - Published: n/a
  - Why: Xcode 26 allows developers to opt-in to several of Swift 6.2's features that will make concurrency more approachable to developers through a compiler setting called 'Approachable Concurrency' or SWIFT_APPROACHABLE_CONCURRENCY.
  - Auth required: no

- [x] **src-33** — Exploring concurrency changes in Swift 6.2
  - URL: https://www.donnywals.com/exploring-concurrency-changes-in-swift-6-2/
  - Author: Donny Wals
  - Published: n/a
  - Why: Apple recognized that Swift concurrency can be difficult to learn and set out to make changes to how concurrency works in Swift 6.2, mainly changing where code will run by default.
  - Auth required: no

- [x] **src-34** — What is @concurrent in Swift 6.2?
  - URL: https://www.donnywals.com/what-is-concurrent-in-swift-6-2/
  - Author: Donny Wals
  - Published: n/a
  - Why: Explains the new @concurrent attribute used when you want to push a function onto a background thread, marking it to always run on the global executor.
  - Auth required: no

- [x] **src-35** — Setting default actor isolation in Xcode 26
  - URL: https://www.donnywals.com/setting-default-actor-isolation-in-xcode-26/
  - Author: Donny Wals
  - Published: n/a
  - Why: New Xcode projects will now, by default, apply an implicit main actor annotation to all your code, which essentially makes your apps single-threaded by default.
  - Auth required: no

- [x] **src-36** — How to plan a migration to Swift 6
  - URL: https://www.donnywals.com/how-to-plan-a-migration-to-swift-6/
  - Author: Donny Wals
  - Published: n/a
  - Why: When migrating to Swift 6, you'll encounter warnings related to sendability and isolation contexts, and you decide whether a model should or shouldn't be sendable depending on whether the switch of isolation context causing the warning is expected.
  - Auth required: no

- [x] **src-37** — Should you opt-in to Swift 6.2's Main Actor isolation?
  - URL: https://www.donnywals.com/should-you-opt-in-to-swift-6-2s-main-actor-isolation/
  - Author: Donny Wals
  - Published: n/a
  - Why: Explores whether and when developers should opt in to Swift 6.2's default main actor isolation feature.
  - Auth required: no

- [x] **src-38** — Swift 6: What's New and How to Migrate
  - URL: https://www.avanderlee.com/concurrency/swift-6-migrating-xcode-projects-packages/
  - Author: Antoine van der Lee
  - Published: n/a
  - Why: Swift 6 mainly focuses on enforcing stricter concurrency checking, and the article outlines a migration strategy: enable upcoming language features for Swift 6, one by one; increase the strict concurrency checking from minimal to targeted and finally to complete.
  - Auth required: no

- [x] **src-39** — Approachable Concurrency in Swift 6.2: A Clear Guide
  - URL: https://www.avanderlee.com/concurrency/approachable-concurrency-in-swift-6-2-a-clear-guide/
  - Author: Antoine van der Lee
  - Published: n/a
  - Why: A guide to Swift 6.2's Approachable Concurrency setting and the changes it brings to default isolation and async function behavior.
  - Auth required: no

- [x] **src-40** — Default Actor Isolation in Swift 6.2
  - URL: https://www.avanderlee.com/concurrency/default-actor-isolation-in-swift-6-2/
  - Author: Antoine van der Lee
  - Published: n/a
  - Why: Default Actor Isolation is a new Swift compiler setting that alters the default behavior of concurrency isolation. Instead of assuming no isolation, like Swift did before, it now assumes that your code should run on the @MainActor unless you say otherwise.
  - Auth required: no

- [x] **src-41** — @concurrent explained with code examples
  - URL: https://www.avanderlee.com/concurrency/concurrent-explained-with-code-examples/
  - Author: Antoine van der Lee
  - Published: n/a
  - Why: Code-driven explanation of the new @concurrent attribute introduced in Swift 6.2 for marking functions that should run on the global concurrent executor.
  - Auth required: no

- [x] **src-42** — @preconcurrency: Incremental migration to concurrency checking
  - URL: https://www.avanderlee.com/concurrency/preconcurrency-checking-swift/
  - Author: Antoine van der Lee
  - Published: n/a
  - Why: The @preconcurrency attribute is part of the tools that help you incrementally migrate to strict concurrency checking.
  - Auth required: no

- [x] **src-43** — What's new in Swift 6.2?
  - URL: https://www.hackingwithswift.com/articles/277/whats-new-in-swift-6-2
  - Author: Paul Hudson
  - Published: n/a
  - Why: Paul Hudson's overview of Swift 6.2 changes including approachable concurrency, default actor isolation, @concurrent and nonisolated(nonsending).
  - Auth required: no

- [x] **src-44** — What's new in Swift 6.0?
  - URL: https://www.hackingwithswift.com/articles/269/whats-new-in-swift-6
  - Author: Paul Hudson
  - Published: n/a
  - Why: The biggest change is that complete concurrency checking is enabled by default. Swift 6 improves concurrency checking further, removing many false-positive data-race warnings that were present in 5.10.
  - Auth required: no

- [x] **src-45** — Making Mistakes with Swift Concurrency
  - URL: https://www.massicotte.org/mistakes-with-concurrency/
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Discusses how Swift 5 mode without warnings can be unsafe, explaining that without compiler checks you cannot use a compiler-based concurrency system.
  - Auth required: no

- [x] **src-46** — Problematic Swift Concurrency Patterns
  - URL: https://www.massicotte.org/problematic-patterns/
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Matt notes that the technology is still young and he has come across techniques that often don't work out in practice.
  - Auth required: no

- [x] **src-47** — A Swift Concurrency Glossary
  - URL: https://www.massicotte.org/concurrency-glossary/
  - Author: Matt Massicotte
  - Published: n/a
  - Why: A comprehensive reference guide for terms, keywords, and annotations related to Swift concurrency.
  - Auth required: no

- [x] **src-48** — Default isolation with Swift 6.2
  - URL: https://www.massicotte.org/default-isolation-swift-6_2/
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Matt Massicotte's deep-dive on Swift 6.2's default isolation feature and how it changes the mental model for writing concurrent Swift code.
  - Auth required: no

- [x] **src-49** — New Concurrency Stuff with 6.1
  - URL: https://www.massicotte.org/concurrency-6_1/
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Survey of the concurrency-related changes that landed in Swift 6.1 from the author of the official Swift 6 migration guide.
  - Auth required: no

- [x] **src-50** — Concurrency Step-by-Step: Conforming to Protocols
  - URL: https://www.massicotte.org/step-by-step-conforming-to-protocols/
  - Author: Matt Massicotte
  - Published: n/a
  - Why: Step-by-step walkthrough of how to handle protocol conformance under Swift's strict concurrency rules.
  - Auth required: no

- [x] **src-51** — Connecting async/await to other Swift code
  - URL: https://www.swiftbysundell.com/articles/connecting-async-await-with-other-swift-code/
  - Author: John Sundell
  - Published: n/a
  - Why: Article on Swift by Sundell covering how async/await connects to existing closure- and Combine-based Swift code.
  - Auth required: no

## Books / papers / repos

- [x] **src-52** — Swift Concurrency by Example - free quick start tutorials for Swift developers
  - URL: https://www.hackingwithswift.com/quick-start/concurrency
  - Author: Paul Hudson
  - Published: n/a
  - Why: Swift Concurrency by Example is the largest free book teaching all aspects of Swift concurrency, walking you through the many and varied ways of running concurrent code in Swift such as async/await, tasks, actors, and more.
  - Auth required: no

- [ ] **src-53** — Swift Concurrency by Example (sample PDF)
  - URL: https://www.hackingwithswift.com/files/swift-concurrency-by-example-sample.pdf
  - Author: Paul Hudson
  - Published: n/a
  - Why: Paul Hudson SWIFT CONCURRENCY BY EXAMPLE HACKING WITH SWIFT — official sample chapter PDF.
  - Auth required: no

- [ ] **src-54** — Practical Swift Concurrency - Make the most out of Concurrency in Swift 6 and beyond
  - URL: https://practicalswiftconcurrency.com/
  - Author: Donny Wals
  - Published: n/a
  - Why: Practical Swift Concurrency: Making the most out of Concurrency in Swift 6.2 and beyond — official book site with chapter overview and sample content.
  - Auth required: no

- [x] **src-55** — swiftlang/swift-migration-guide
  - URL: https://github.com/swiftlang/swift-migration-guide
  - Author: swiftlang
  - Published: n/a
  - Why: The swiftlang/swift-migration-guide repository contains the source for The Swift Concurrency Migration Guide, which is built using Swift-DocC.
  - Auth required: no

- [x] **src-56** — swift-migration-guide/Guide.docc/CommonProblems.md
  - URL: https://github.com/swiftlang/swift-migration-guide/blob/main/Guide.docc/CommonProblems.md
  - Author: swiftlang
  - Published: n/a
  - Why: Common migration problems and solutions related to Swift concurrency — guidelines for working with Swift's concurrency system, including Sendable conformance and thread safety considerations.
  - Auth required: no

- [x] **src-57** — SE-0414: Region Based Isolation
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0414-region-based-isolation.md
  - Author: n/a
  - Published: n/a
  - Why: Loosens Sendable rules by introducing a control-flow-sensitive diagnostic that determines whether a non-Sendable value can safely be transferred over an isolation boundary by introducing the concept of isolation regions.
  - Auth required: no

- [x] **src-58** — SE-0337: Incremental Migration to Concurrency Checking
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0337-support-incremental-migration-to-concurrency-checking.md
  - Author: n/a
  - Published: n/a
  - Why: Provides a roadmap towards full, strict concurrency checking — introduces @preconcurrency attribute and @preconcurrency import to migrate code while interoperating with modules that have not yet adopted concurrency.
  - Auth required: no

- [x] **src-59** — SE-0304: Structured Concurrency
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0304-structured-concurrency.md
  - Author: n/a
  - Published: n/a
  - Why: A task is the basic unit of concurrency in the system. Every asynchronous function is executing in a task. In other words, a task is to asynchronous functions, what a thread is to synchronous functions.
  - Auth required: no

- [x] **src-60** — SE-0306: Actors
  - URL: https://github.com/swiftlang/swift-evolution/blob/main/proposals/0306-actors.md
  - Author: n/a
  - Published: n/a
  - Why: The Swift concurrency model intends to provide a safe programming model that statically detects data races and other common concurrency bugs — defines actor types and their isolation rules.
  - Auth required: no

- [ ] **src-61** — apple/swift-async-algorithms: Async Algorithms for Swift
  - URL: https://github.com/apple/swift-async-algorithms
  - Author: Apple
  - Published: n/a
  - Why: Swift Async Algorithms is an open-source package of asynchronous sequence and advanced algorithms that involve concurrency, along with their related types — includes debounce, throttle, combineLatest, merge, zip.
  - Auth required: no

- [ ] **src-62** — swift-async-algorithms/README.md
  - URL: https://github.com/apple/swift-async-algorithms/blob/main/README.md
  - Author: Apple
  - Published: n/a
  - Why: AsyncAlgorithms is a package for algorithms that work with values over time. That includes those primarily about time, like debounce and throttle, but also algorithms about order like combineLatest and merge.
  - Auth required: no

- [ ] **src-63** — pointfreeco/swift-concurrency-extras: Useful, testable Swift concurrency.
  - URL: https://github.com/pointfreeco/swift-concurrency-extras
  - Author: Point-Free (Brandon Williams, Stephen Celis)
  - Published: n/a
  - Why: Some asynchronous code is notoriously difficult to test in Swift due to how suspension points are processed by the runtime. The library comes with withMainSerialExecutor that attempts to run all tasks spawned in an operation serially and deterministically.
  - Auth required: no

- [ ] **src-64** — groue/Semaphore: A Synchronization Primitive for Swift Concurrency
  - URL: https://github.com/groue/Semaphore
  - Author: Gwendal Roué
  - Published: n/a
  - Why: AsyncSemaphore is a traditional counting semaphore. Unlike DispatchSemaphore, it does not block any thread. Instead, Swift concurrency tasks are suspended "awaiting" for the semaphore.
  - Auth required: no

---

## Manual additions

<!-- Add new URLs here, one per line, e.g. -->
<!-- - https://example.com/foo — Optional title -->

## Gap fills

<!-- (Filled later if Phase 4 finds gaps.) -->
