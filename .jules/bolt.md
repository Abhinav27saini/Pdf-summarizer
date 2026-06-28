## 2024-06-25 - AsyncOpenAI Client Instantiation Overhead
**Learning:** Instantiating the `AsyncOpenAI` client is surprisingly slow (~0.04s per instantiation). In an application processing many small tasks or chunks in a map-reduce pipeline, recreating the client per-request or per-chunk creates a significant performance bottleneck.
**Action:** Always cache the `AsyncOpenAI` client instance globally or reuse it across the application lifecycle rather than creating it per-request.
