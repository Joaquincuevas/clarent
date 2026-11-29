# Spurious detections of cyclic references

Source: https://github.com/pydantic/pydantic/issues/9545 (opened 2024-06-02T16:21:00Z). Everything below is copied verbatim from the thread, up to 2026-10-30T22:15:03Z (exclusive).

## Issue body

### Description

When executing `Model.model_validate(json.loads(…))`, I get spurious detections of cyclic references.

### Example Code

Code: [main.py](https://github.com/user-attachments/files/15526020/main.py.log).
Data: [x.json](https://github.com/user-attachments/files/15526022/x.json).
Output: [out.log](https://github.com/user-attachments/files/15526023/out.log).

### Python, Pydantic & OS Version

```
             pydantic version: 2.7.2
        pydantic-core version: 2.18.3
          pydantic-core build: profile=release pgo=true
                 install path: /tmp/tmp.FatuH39eQH/venv/lib/python3.12/site-packages/pydantic
               python version: 3.12.3 (main, Apr 23 2024, 09:16:07) [GCC 13.2.1 20240417]
                     platform: Linux-6.5.5-arch1-1-x86_64-with-glibc2.39
             related packages: typing_extensions-4.12.1
                       commit: unknown
```

## Comment 1 — 2024-06-03T10:13:43Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-2144816597

<details>

<summary>Code:</summary>

```python
from __future__ import annotations
from typing import Literal, Annotated
from collections.abc import Iterable
from pydantic import BaseModel, ConfigDict, Field


type FullPath = str


class ReferenceConst(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Const"] = "Const"
    path: FullPath


class ReferenceInd(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Ind"] = "Ind"
    path: FullPath


class ReferenceConstruct(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Construct"] = "Construct"
    ind_path: FullPath
    path: FullPath


type Reference = Annotated[ReferenceConst | ReferenceInd | ReferenceConstruct, Field(discriminator="type")]


class PrintingVariants(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    default: str
    full_path: str
    no_notations: str
    low_level: str
    default_pretty: str
    references: list[Reference]

    def __hash__(self) -> int:
        return hash((self.default, self.full_path, self.no_notations, self.low_level, tuple(self.references)))


class HypKindAssumption(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Assumption"] = "Assumption"


class HypKindDefinition(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Definition"] = "Definition"
    value: PrintingVariants


type HypKind = Annotated[HypKindAssumption | HypKindDefinition, Field(discriminator="type")]


class Hyp(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    name: str
    type_: PrintingVariants
    kind: HypKind


class Goal(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    hyps: list[Hyp]
    concl: PrintingVariants

    def __hash__(self) -> int:
        return hash((tuple(self.hyps), self.concl))


class TacticKindPrimitive(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Primitive"] = "Primitive"
    s: str


class TacticKindBuiltin(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Builtin"] = "Builtin"
    s: str


class TacticKindAlias(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Alias"] = "Alias"
    s: str


class TacticKindML(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["ML"] = "ML"
    s: str


type TacticKind = Annotated[TacticKindPrimitive | TacticKindBuiltin | TacticKindAlias | TacticKindML, Field(discriminator="type")]


class EventSequence(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Sequence"] = "Sequence"
    elements: list[Event]

    def __hash__(self) -> int:
        return hash(tuple(self.elements))


class EventDispatch(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Dispatch"] = "Dispatch"
    goals_before: list[Goal]
    branches: list[Event]

    def __hash__(self) -> int:
        return hash(tuple(self.branches))


class EventTactic(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Tactic"] = "Tactic"
    goals_before: list[Goal]
    goals_after: list[Goal]
    kind: TacticKind
    tactic: PrintingVariants
    details: Event


class EventMessage(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True)

    type: Literal["Message"] = "Message"
    message: str


type Event = Annotated[EventSequence | EventDispatch | EventTactic | EventMessage, Field(discriminator="type")]

import json

EventTactic.model_validate(json.load(open("x.json")))
```

</details>

<details>

<summary>Output:</summary>

```sh
Traceback (most recent call last):


[... cut by evals/fetch.py ...]

## Comment 2 — 2024-06-03T16:15:03Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-2145617346

Yikes. Any chance you could narrow that down to a semi-minimal repro? Thanks for the bug report!

## Comment 3 — 2024-08-01T19:42:23Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-2263837862

Hmm, I'm not able to repro this - is this still an issue for folks on v2.8.2?

## Comment 4 — 2024-08-12T06:33:33Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-2283201455

> Hmm, I'm not able to repro this - is this still an issue for folks on v2.8.2?

Yes:
```
user@notebook:/tmp/tmp.PxDyboOlwj$ python -c "import pydantic.version; print(pydantic.version.version_info())"
             pydantic version: 2.8.2
        pydantic-core version: 2.20.1
          pydantic-core build: profile=release pgo=false
                 install path: /usr/lib/python3.12/site-packages/pydantic
               python version: 3.12.4 (main, Jun  7 2024, 06:33:07) [GCC 14.1.1 20240522]
                     platform: Linux-6.5.5-arch1-1-x86_64-with-glibc2.40
             related packages: mypy-1.11.1 typing_extensions-4.12.2
                       commit: unknown
user@notebook:/tmp/tmp.PxDyboOlwj$ wget -nv -O main.py https://github.com/user-attachments/files/15526020/main.py.log && wget -nv -O x.json https://github.com/user-attachments/files/15526022/x.json
2024-08-12 08:32:04 URL:https://objects.githubusercontent.com/github-production-repository-file-5c1aeb/90194616/15526020?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIAVCODYLSA53PQK4ZA%2F20240812%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Date=20240812T063150Z&X-Amz-Expires=300&X-Amz-Signature=a2acbb115eebd488d6d4591d4e38d3ec18597e35ca01986edb0b00c52bfaf8ec&X-Amz-SignedHeaders=host&actor_id=0&key_id=0&repo_id=90194616&response-content-disposition=attachment%3Bfilename%3Dmain.py.log&response-content-type=text%2Fx-log [3684/3684] -> "main.py" [1]
2024-08-12 08:32:05 URL:https://objects.githubusercontent.com/github-production-repository-file-5c1aeb/90194616/15526022?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=AKIAVCODYLSA53PQK4ZA%2F20240812%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Date=20240812T062957Z&X-Amz-Expires=300&X-Amz-Signature=1c723bf42d5688bb58e46483c93861f49cfac25f638c0536c111e681a7438d51&X-Amz-SignedHeaders=host&actor_id=0&key_id=0&repo_id=90194616&response-content-disposition=attachment%3Bfilename%3Dx.json&response-content-type=application%2Fjson [3217793/3217793] -> "x.json" [1]
user@notebook:/tmp/tmp.PxDyboOlwj$ python main.py 
Traceback (most recent call last):
  File "/tmp/tmp.PxDyboOlwj/main.py", line 157, in <module>
    EventTactic.model_validate(json.load(open("x.json")))
  File "/usr/lib/python3.12/site-packages/pydantic/main.py", line 568, in model_validate
    return cls.__pydantic_validator__.validate_python(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
pydantic_core._pydantic_core.ValidationError: 39 validation errors for EventTactic
details.Sequence.elements.1.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Sequence.elements.1.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Sequence.elements.1.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Tactic.details.Sequence.elements.0.Tactic.details.Sequence.elements.1.Tactic.details.Tactic.det

[... cut by evals/fetch.py ...]

## Comment 5 — 2025-09-29T18:47:12Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-3348587909

The bug still persists to this day, with Python 3.13.7 + Pydantic 2.11.9. I suggest we re-open this ticket.

## Comment 6 — 2025-10-26T09:20:44Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-3448253183

Keen to reopen but this would need to be minimized first -- this is going to take quite some time for me to figure out what's happening, and it's not clear to me if the cyclic reference is expected here.

## Comment 7 — 2025-10-26T12:43:11Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-3448484999

The model here is just a simple ADT, and the data to be validated is freshly deserialized from JSON, so there could not be any cyclic references here.

## Comment 8 — 2025-10-26T23:19:41Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-3449005179

> this would need to be minimized first

According to my experience, this issue happens only when dealing with huge input data; I have remarkably similar use cases --- a bunch of AST dumps from lean --- and only the larger ones cause this bug.

## Comment 9 — 2025-10-27T21:15:20Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-3453366822

Here is a minimal example, it does not work starting with depth equal to 256:
```python
from __future__ import annotations
from typing import Optional
import json
from pydantic import BaseModel

class A(BaseModel):
    a: Optional[A]

n = 256
s = "{\"a\": " * n + "null" + "}" * n
A.model_validate(json.loads(s))
```

While searching for it, I also found the following snippet that hangs for no reason, with the depth starting at 128:
```python
from __future__ import annotations
from typing import Literal, Annotated
from pydantic import BaseModel, Field

class EventSequence(BaseModel):
    type: Literal["Sequence"] = "Sequence"
    elements: list[Event]

class EventTactic(BaseModel):
    type: Literal["Tactic"] = "Tactic"
    details: Event

type Event = Annotated[EventSequence | EventTactic, Field(discriminator="type")]

def deep(n):
    return EventTactic(details=deep(n - 1)) if n > 0 else EventSequence(elements=[])

event = deep(128)
event.model_dump()
```

## Comment 10 — 2026-10-17T21:52:39Z — https://github.com/pydantic/pydantic/issues/9545#issuecomment-6241789522

@Viicos confirmed this is still reproducing on the latest release: pydantic 2.14.1 / pydantic-core 2.50.1 (Oct 2026).

**Validation repro** (from @afdw above, depth 256, no actual cycle in the input):

```python
from __future__ import annotations
from typing import Optional
import json
from pydantic import BaseModel

class A(BaseModel):
    a: Optional[A]

n = 256
s = "{\"a\": " * n + "null" + "}" * n
A.model_validate(json.loads(s))
```

Still raises:
pydantic_core._pydantic_core.ValidationError: 1 validation error for A
a.a.a.a.a... (256 deep)
Recursion error - cyclic reference detected [type=recursion_loop]


**Serialization repro** (discriminated union, depth 128):

```python
from __future__ import annotations
from typing import Literal, Annotated
from pydantic import BaseModel, Field

class EventSequence(BaseModel):
    type: Literal["Sequence"] = "Sequence"
    elements: list[Event]

class EventTactic(BaseModel):
    type: Literal["Tactic"] = "Tactic"
    details: Event

type Event = Annotated[EventSequence | EventTactic, Field(discriminator="type")]

def deep(n):
    return EventTactic(details=deep(n - 1)) if n > 0 else EventSequence(elements=[])

event = deep(128)
event.model_dump()
```

Behavior has changed since the last report. It no longer hangs, it now fails fast with:

ValueError: Circular reference detected (depth exceeded)


So there are two separate false positives here, one on validation (`recursion_loop`) and one on serialization (`Circular reference detected`), both triggered by deeply nested but fully acyclic structures. Neither input has a real cycle.

Given this reproduces cleanly on current main, is this still expected to need a smaller minimal case, or is the one above enough to act on?
