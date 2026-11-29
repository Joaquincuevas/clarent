# Exponential perfomance drop (100k%) for edge cases serialization in `pydantic>=2.11.0b1` (0.044 seconds -> 183.207 seconds)

Source: https://github.com/pydantic/pydantic/issues/12800 (opened 2026-02-12T04:13:06Z). Everything below is copied verbatim from the thread, up to 2026-02-16T14:27:02Z (exclusive).

## Issue body

### Initial Checks

- [x] I confirm that I'm using Pydantic V2

## Greetings

Hey here!

## Summary
Exponential serialization perfomance drop for **really** edge-case scenario (which we unfortunately encountered).

## Context:
- we have been using `pydantic` as our core component for over 1.5 years now;
- we have deep inheritance hierarchies (up to 5 levels of model inheritance);
- we have heavily nested entity structures (nesting depth reaches up to 8 levels);
- we have large union types that use `Discriminator` (17 entities in the largest union);
- we have large serialized payloads (my initial debug entity was 17k lines of JSON);

### What happened:
After adding an ordinary `field_validator` we had serialization time increased from `0.044` seconds to `183.207` seconds (for the entity of 17k lines), which is about: (183.163 / 0.044) × 100% = **416279%** increase.

Here's a simplified version of the original code that has caused the perfomance issue:
```python
class FooType(StrEnum):
    FOO_ENABLED = "foo_enabled"
    FOO_DISABLED = "foo_disabled"

class InnerTool(BaseModel):
    foo: FooType = FOO_ENABLED

class WrapTool(BaseModel):
    tool: InnerTool
    context_settings: dict[str, Any]

    # START OF NEW CODE:
    @field_validator("tool")
    @classmethod
    def _model_validate_tool(
        cls,
        tool: Tool,
        info: ValidationInfo,
    ) -> Tool:
        # Automatically set context for `InnerTool` in runtime
        context_settings = info.data.get("context_settings")
        if not context_settings:
            return tool

        if isinstance(tool, InnerTool):
            if "foo" in context_settings:
                tool.foo = context_settings["foo"]

        return tool
    # END OF NEW CODE
```

#### What we did after that:
- we discovered the perfomance drop some time later;
- we use `FastAPI`, if was fully blocked while serializing the response and was not responding to any other requests for a few minutes straight;
- unfortunately we had the code untested for some time, so we had to trace back at what commit the perfomance drop had happened;
- then we had to debug what lines of code had caused this behaviour;
- the harderst part was to create an MRE for this, this alone has taken about 10 hours of concentrated work;

## What seems to be the issue:
- the core (?) issue seems to be setting `entity.enum_field = "string_value"` inside `field_validator`;
- but it also happens ONLY if some other model has `@model_serializer(mode="wrap")` overridden (yes, I know it sounds really strange);

### How I have fixed it (temporary solution, perhaps?):
I simply coersed string values to enums.

**Before:**
```python
if "foo" in context_settings:
    tool.foo = context_settings["foo"]
```

**After:**
```python
if "foo" in context_settings:
    tool.foo = FooType(context_settings["foo"])
```

**Result:**
Before `field_validator`: 0.044 seconds;
Without coersion: 183.207 seconds;
With coersion: 0.041 seconds;

## MRE:
Below is the MRE.
The 'base' time for the serialization is 5 seconds (if you just copy and paste the code).
Since there **many** variables that somehow affect this issue, I tried to leave all of them and separate them by 'cases'.
I also couldn't make this any smaller, because it has **a lot of** variables that affect the perfomance...

### Code
```python
# /// script
# dependencies = [
#     "pydantic==2.12.5",
# ]
# requires-python = ">=3.11"
# ///

# ruff: noqa: T201
# ruff: noqa: E501

from __future__ import annotations as _annotations

import copy
import time
from enum import Enum, StrEnum
from typing import TYPE_CHECKING, Annotated, Any, Final, Literal

from pydantic import (
    BaseModel,
    Discriminator,
    TypeAdapter,
    __version__,
    field_validator,
    model_serializer,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from pydantic_core.core_schema import SerializationInfo, ValidationInfo


# BASE BENCHMARK: 5s


class DataType(StrEnum):
    STRING = "st

[... cut by evals/fetch.py ...]
