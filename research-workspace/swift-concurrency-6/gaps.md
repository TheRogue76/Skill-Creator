# Coverage gaps

No gaps. Every implied subtopic from `topic.md` is covered by at least one
notes file with `status: complete`.

Coverage map (informational — each implied subtopic to representative notes):

- Core async/await, Tasks, TaskGroup, structured concurrency — covered by
  src-1, src-5, src-6, src-16, src-17, src-22, src-23, src-26, src-51, src-52,
  src-59.
- Actors, isolation, MainActor, global actors — covered by src-3, src-18,
  src-21, src-27, src-37, src-40, src-43, src-47, src-48, src-60.
- Sendable and data-race safety — covered by src-4, src-21, src-31, src-38,
  src-44, src-56, src-57, src-58.
- Strict concurrency in Swift 5 (-strict-concurrency flag and levels) —
  covered by src-3, src-7, src-8, src-9, src-44, src-58.
- Swift 6 language mode (what changed, breaking changes) — covered by src-9,
  src-12, src-24, src-38, src-44, src-56.
- Swift 6.2 approachable concurrency (default actor isolation,
  `nonisolated(nonsending)`, `@concurrent`, single-threaded mode) — covered by
  src-11, src-13, src-14, src-15, src-27, src-28, src-32, src-33, src-34,
  src-35, src-37, src-39, src-40, src-41, src-43, src-48, src-50.
- Migration path (5 → strict concurrency → 6 → 6.2) — covered by src-2,
  src-7, src-8, src-9, src-10, src-24, src-36, src-38, src-42, src-55,
  src-56, src-58.
- Common migration pitfalls — covered by src-24, src-36, src-42, src-45,
  src-46, src-50, src-56.
- Tooling/build settings (Xcode, SPM, compiler flags, upcoming feature
  flags) — covered by src-3, src-8, src-9, src-32, src-35, src-38, src-43,
  src-50, src-58.
- Interop with Objective-C / completion handlers / delegates / GCD —
  covered by src-2, src-10, src-13, src-16, src-19, src-20, src-22, src-24,
  src-46, src-51, src-52, src-58, src-60.

Note: src-29 and src-30 have `status: needs-paste` (YouTube transcripts the
user can paste later) and were intentionally skipped per the spec. Their
absence does not create a gap because the listed sources above already cover
the relevant subtopics.
