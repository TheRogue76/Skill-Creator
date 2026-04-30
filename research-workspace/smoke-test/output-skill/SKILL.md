---
name: smoke-test
description: A clean test skill — every claim cited, [NEEDS-SOURCE] used correctly. Should validate cleanly with zero errors and zero warnings.
---

# Smoke Test (clean)

## Overview

Swift Concurrency is Apple's structured concurrency model ([src-1](sources.md#src-1)). Actors serialize access to their mutable state ([src-1](sources.md#src-1)) ([src-2](sources.md#src-2)).

## Key concepts

> "An actor is a reference type that protects access to its mutable state."
> ([src-1](sources.md#src-1))

Calls to actor-isolated methods from outside the actor must be `await`ed ([src-2](sources.md#src-2)).

## Patterns

- Use `nonisolated` for work that doesn't need actor isolation ([src-1](sources.md#src-1)).

## Open questions

### TaskGroup cancellation

[NEEDS-SOURCE]

## Sources

See [sources.md](sources.md).
