
from __future__ import annotations

import queue
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Callable, Iterable, Sequence

Transform = Callable[[bytes], bytes]


@dataclass(frozen=True)
class ImageJob:
    image_id: str
    data: bytes


@dataclass(frozen=True)
class TransformResult:
    index: int
    image_id: str
    data: bytes | None
    error: str | None


class ImagePipeline:
    def __init__(self, max_workers: int = 4, memory_limit_bytes: int = 16_000_000):
        if max_workers < 1:
            raise ValueError("max_workers must be positive")
        if memory_limit_bytes < 1:
            raise ValueError("memory_limit_bytes must be positive")

        self.max_workers = max_workers
        self.memory_limit_bytes = memory_limit_bytes

    @staticmethod
    def _run_one(
        index: int,
        job: ImageJob,
        transforms: Sequence[Transform],
    ) -> TransformResult:
        data = job.data

        try:
            for transform in transforms:
                data = transform(data)
        except Exception as exc:
            return TransformResult(
                index=index,
                image_id=job.image_id,
                data=None,
                error=f"{type(exc).__name__}: {exc}",
            )

        return TransformResult(
            index=index,
            image_id=job.image_id,
            data=data,
            error=None,
        )

    def run(
        self,
        jobs: Iterable[ImageJob],
        transforms: Sequence[Transform],
    ) -> list[TransformResult]:
        done: queue.Queue[TransformResult | BaseException] = queue.Queue()
        results: dict[int, TransformResult] = {}
        admitted_bytes: dict[int, int] = {}

        job_iter = iter(jobs)
        pending = next(job_iter, None)

        next_index = 0
        current_workers = 0
        current_memory_bytes = 0

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:

            while pending is not None or current_workers > 0:

                while pending is not None and current_workers < self.max_workers:
                    job_size = len(pending.data)

                    can_admit = (
                        current_memory_bytes + job_size
                        <= self.memory_limit_bytes
                        or current_workers == 0
                    )

                    if not can_admit:
                        break

                    index = next_index
                    next_index += 1

                    current_workers += 1
                    current_memory_bytes += job_size
                    admitted_bytes[index] = job_size

                    future = executor.submit(
                        self._run_one,
                        index,
                        pending,
                        transforms,
                    )

                    def on_complete(future, index=index, job=pending):
                        try:
                            result = future.result()
                        except BaseException as exc:
                            # Preserve BaseException so run() can re-raise it
                            # in the calling thread instead of hanging on done.get().
                            done.put(exc)
                            return

                        done.put(result)

                    future.add_done_callback(on_complete)

                    pending = next(job_iter, None)

                if current_workers > 0:
                    finished = done.get()

                    if isinstance(finished, BaseException):
                        # Re-raise the original exception from run().
                        raise finished

                    current_workers -= 1
                    current_memory_bytes -= admitted_bytes.pop(finished.index)

                    results[finished.index] = finished

        return [results[i] for i in range(next_index)]
