---
id: src-52
url: https://www.hackingwithswift.com/quick-start/concurrency
title: Swift Concurrency by Example
author: Paul Hudson
accessed: 2026-05-01
type: book
status: complete
transcript_url: null
---

## Key concepts

> "Swift Concurrency by Example is the largest free book teaching all aspects of Swift concurrency, walking you through the many and varied ways of running concurrent code in Swift such as async/await, tasks, actors, and more."
> (SRC: src-52 §Overview)

- The book is organized into chapters covering Introduction, Async/await, Sequences and streams, Tasks and task groups, Actors, Testing, and Solutions (SRC: src-52 §Overview).

## Behaviors and patterns

### Chapter Introduction

- Includes a section "This stuff is hard" (SRC: src-52 §Chapter Introduction).
- Includes a section "How to follow this guide" (SRC: src-52 §Chapter Introduction).
- Covers "Concurrency vs parallelism" (SRC: src-52 §Chapter Introduction).
- Covers "Understanding threads and queues" (SRC: src-52 §Chapter Introduction).
- Covers "Main thread and main queue: what's the difference?" (SRC: src-52 §Chapter Introduction).
- Covers "Where is Swift concurrency supported?" (SRC: src-52 §Chapter Introduction).
- Includes a "Dedication" section (SRC: src-52 §Chapter Introduction).

### Chapter Async/await

- Covers "What is a synchronous function?" (SRC: src-52 §Chapter Async/await).
- Covers "What is an asynchronous function?" (SRC: src-52 §Chapter Async/await).
- Covers "How to create and call an async function" (SRC: src-52 §Chapter Async/await).
- Covers "How to call async throwing functions" (SRC: src-52 §Chapter Async/await).
- Covers "What calls the first async function?" (SRC: src-52 §Chapter Async/await).
- Covers "What's the performance cost of calling an async function?" (SRC: src-52 §Chapter Async/await).
- Covers "How to create and use async properties" (SRC: src-52 §Chapter Async/await).
- Covers "How to call an async function using async let" (SRC: src-52 §Chapter Async/await).
- Covers "Sending data safely across actor boundaries" (SRC: src-52 §Chapter Async/await).
- Covers "What's the difference between await and async let?" (SRC: src-52 §Chapter Async/await).
- Covers "Why can't we call async functions using async var?" (SRC: src-52 §Chapter Async/await).
- Covers "How to use continuations to convert completion handlers into async functions" (SRC: src-52 §Chapter Async/await).
- Covers "How to create continuations that can throw errors" (SRC: src-52 §Chapter Async/await).
- Covers "How to store continuations to be resumed later" (SRC: src-52 §Chapter Async/await).
- Covers "How to fix the error 'async call in a function that does not support concurrency'" (SRC: src-52 §Chapter Async/await).

### Chapter Sequences and streams

- Covers "What's the difference between Sequence, AsyncSequence, and AsyncStream?" (SRC: src-52 §Chapter Sequences and streams).
- Covers "How to loop over an AsyncSequence using for await" (SRC: src-52 §Chapter Sequences and streams).
- Covers "How to manipulate an AsyncSequence using map(), filter(), and more" (SRC: src-52 §Chapter Sequences and streams).
- Covers "How to create a custom AsyncSequence" (SRC: src-52 §Chapter Sequences and streams).
- Covers "How to convert an AsyncSequence into a Sequence" (SRC: src-52 §Chapter Sequences and streams).
- Covers "How to create and use AsyncStreams to return buffered data" (SRC: src-52 §Chapter Sequences and streams).

### Chapter Tasks and task groups

- Covers "What are tasks and task groups?" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to create and run a task" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "What's the difference between a task and a detached task?" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to make a task sleep" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to get a Result from a task" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to control the priority of a task" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "Understanding how priority escalation works" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to cancel a Task" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to voluntarily suspend a task" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to create a task group and add tasks to it" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to cancel a task group" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to handle different result types in a task group" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to discard results in a task group" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "What's the difference between async let, tasks, and task groups?" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to make async command-line tools and scripts" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to create and use task local values" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "How to run tasks using SwiftUI's task() modifier" (SRC: src-52 §Chapter Tasks and task groups).
- Covers "Is it efficient to create many tasks?" (SRC: src-52 §Chapter Tasks and task groups).

### Chapter Actors

- Covers "What is an actor and why does Swift have them?" (SRC: src-52 §Chapter Actors).
- Covers "How to create and use an actor in Swift" (SRC: src-52 §Chapter Actors).
- Covers "Understanding actor initialization" (SRC: src-52 §Chapter Actors).
- Covers "How to make function parameters isolated" (SRC: src-52 §Chapter Actors).
- Covers "How to make parts of an actor nonisolated" (SRC: src-52 §Chapter Actors).
- Covers "How to use @MainActor to run code on the main queue" (SRC: src-52 §Chapter Actors).
- Covers "Who decides which actor code runs on?" (SRC: src-52 §Chapter Actors).
- Covers "Understanding how global actor inference works" (SRC: src-52 §Chapter Actors).
- Covers "What is actor hopping and how can it cause problems?" (SRC: src-52 §Chapter Actors).
- Covers "What is actor reentrancy and how can it cause problems?" (SRC: src-52 §Chapter Actors).
- Covers "What's the difference between actors, classes, and structs?" (SRC: src-52 §Chapter Actors).
- Includes a section flagged "Important: Do not use an actor for your SwiftUI data models" (SRC: src-52 §Chapter Actors).

### Chapter Testing

- Covers "Introduction to testing Swift concurrency" (SRC: src-52 §Chapter Testing).
- Covers "How to write basic async tests" (SRC: src-52 §Chapter Testing).
- Covers "How to handle concurrency errors in unit tests" (SRC: src-52 §Chapter Testing).
- Covers "How to test completion handlers with Swift Testing and XCTest" (SRC: src-52 §Chapter Testing).
- Covers "How to test AsyncSequence and AsyncStream" (SRC: src-52 §Chapter Testing).
- Covers "How to set a time limit for concurrent tests" (SRC: src-52 §Chapter Testing).
- Covers "How to force concurrent tests to run on a specific actor" (SRC: src-52 §Chapter Testing).
- Covers "How to serialize parameterized tests with Swift Testing" (SRC: src-52 §Chapter Testing).

### Chapter Solutions

- Covers "How to download JSON from the internet and decode it into any Codable type" (SRC: src-52 §Chapter Solutions).

## Caveats and pitfalls

- The Actors chapter includes a topic explicitly titled "Important: Do not use an actor for your SwiftUI data models" (SRC: src-52 §Chapter Actors).
- The Introduction chapter opens with a topic titled "This stuff is hard" (SRC: src-52 §Chapter Introduction).

## Related claims worth verifying

- The index page lists chapter and section titles only; the substantive content of each section is on individual pages not captured here (SRC: src-52 §Overview). Each listed topic likely needs its own source if used in synthesis.
- "Where is Swift concurrency supported?" suggests platform/version availability constraints discussed within the book (SRC: src-52 §Chapter Introduction). Likely needs the chapter page or another source.
- "Sending data safely across actor boundaries" implies coverage of Sendable but the index does not confirm specific terminology (SRC: src-52 §Chapter Async/await). Likely needs the chapter page.
- "Understanding how global actor inference works" implies coverage of global actor isolation inference (SRC: src-52 §Chapter Actors). Likely needs the chapter page or Swift evolution proposal.
