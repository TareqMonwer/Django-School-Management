---
name: first-principles
description: Codebase engineering principles for distributed Django applications. Use when implementing or reviewing features in this repository.
---

# First Principles To Maintain For This Codebase

- Write code assuming the system will be handling concurrent requests in distributed system.
- SQL/ORM Codes must be well written in terms of performance, best practice oriented and ignore N+1 queries, lazy queries and other common pitfalls like overfetching and underfetching.
- Templates should not contain business rules and be performant jinja2 templates.
- Views are better coming from business domain related services, instead of all being written in one view method and one single file.
- Models should be fat, model files should be smaller, and signals should be ignored as we're building under distributed environment.
- Methods/Functions should be smaller, ideally under 20-25 lines.
- External calls should come from a custom client.
- Celery tasks should follow proper distributed task/queue/event management rules. DLQ, Ack, lost job between crash and some common issues needs to be addressed solved and taken note of.

