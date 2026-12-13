
# PixelFlow: Concurrent Image Transformations

## Background

PixelFlow is a production-grade batch image processing pipeline. Each image must pass through the same ordered sequence of transformations, while independent images should be processed concurrently. The pipeline must also produce deterministic results and respect worker and memory limits.

## Task

Implement an in-memory image processing pipeline that supports **ordered transformations, concurrent image processing, failure isolation, and deterministic result ordering**. The pipeline must also enforce FIFO admission and an in-flight memory budget based on the original image data size. Input jobs should be consumed lazily rather than materializing the entire batch, while maintaining correctness under concurrency and edge cases.

## What This Problem Tests

- **Concurrent task execution** and thread pools
- **Ordered processing** within each task
- **Deterministic result ordering**
- **Exception handling** and failure isolation
- **FIFO scheduling and admission control**
- **Memory budgeting** and in-flight resource management
- **Bounded lazy iteration**
- **Worker limits** and concurrency control
- **State management** and edge-case handling in concurrent systems
- **Core language features and standard library concurrency APIs**

---

## Next step

This page is a short overview. The full problem statement — detailed requirements, which files to edit, and how to run the tests — is in [README.md](./README.md). Read it before you start.
