# Memory leak in model_rebuild(force=True)

Source: https://github.com/pydantic/pydantic/issues/12446 (opened 2025-10-24T11:57:16Z). Everything below is copied verbatim from the thread, up to 2026-01-10T17:25:14Z (exclusive).

## Issue body

### Initial Checks

- [x] I confirm that I'm using Pydantic V2

### Description

There appears to be a memory leak when calling `model_rebuild(force=True)` on models that have recursive dependencies.

The attached code provides a simple example. When running the test, the memory of the process gradually increases.

### Example Code

```Python
from typing import Annotated, List, Literal, Union

from pydantic import BaseModel, Field


Block = Annotated[
    Union[
        "Collection",
        "BlockGroup",
        "PredictiveModel",
    ],
    Field(discriminator="type"),
]


class PredictiveModel(BaseModel):
    type: Literal["predictive_model"]
    result: str


class BlockGroup(BaseModel):
    type: Literal["block_group"]
    blocks: List[Block] = []


class Collection(BaseModel):
    type: Literal["collection"]
    before_run: List[Block] = []
    after_run: List[Block] = []


def test_rebuild():
    i = 0
    while True:
        Collection.model_rebuild(force=True)
        BlockGroup.model_rebuild(force=True)
        PredictiveModel.model_rebuild(force=True)

        print(i)
        i += 1
```

### Python, Pydantic & OS Version

```Text
pydantic version: 2.12.3
        pydantic-core version: 2.41.4
          pydantic-core build: profile=release pgo=false
               python version: 3.13.5 (main, Jun 11 2025, 15:36:57) [Clang 16.0.0 (clang-1600.0.26.6)]
                     platform: macOS-26.0.1-arm64-arm-64bit-Mach-O
             related packages: mypy-1.18.2 typing_extensions-4.15.0
                       commit: unknown
```

## Comment 1 — 2025-10-30T07:56:42Z — https://github.com/pydantic/pydantic/issues/12446#issuecomment-3466524015

I've been testing a memory leak analysis tool I've been developing ([memalot](https://pypi.org/project/memalot/)), and I've done some analysis of this.

To me, this looks like an issue where old `SchemaSerializer` and `SchemaValidator` objects hang around after the rebuild. Here's a slightly modified version of the original code:

```python
import gc
import os
from typing import Annotated, List, Literal, Union

import psutil
from memalot import leak_monitor
from pydantic import BaseModel, Field
from pydantic.v1.main import ModelMetaclass
from pydantic_core import SchemaValidator, SchemaSerializer

Block = Annotated[
    Union[
        "Collection",
        "BlockGroup",
        "PredictiveModel",
    ],
    Field(discriminator="type"),
]


class PredictiveModel(BaseModel):
    type: Literal["predictive_model"]
    result: str


class BlockGroup(BaseModel):
    type: Literal["block_group"]
    blocks: List[Block] = []

class Collection(BaseModel):
    type: Literal["collection"]
    before_run: List[Block] = []
    after_run: List[Block] = []


def main():
    i = 0
    for _ in range(10000):
        _do_rebuild()
        i += 1
        if i % 1000 == 0:
            gc.collect()
            print(i)
            print(
                f"Current RSS: {psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024):.2f} MB")
            schema_serializer_count = 0
            schema_validator_count = 0
            for obj in gc.get_objects():
                if isinstance(obj, SchemaSerializer):
                    schema_serializer_count += 1
                if isinstance(obj, SchemaValidator):
                    schema_validator_count += 1
            print(f"SchemaSerializer count: {schema_serializer_count}")
            print(f"SchemaValidator count: {schema_validator_count}")

def _do_rebuild():
    Collection.model_rebuild(force=True)
    BlockGroup.model_rebuild(force=True)
    PredictiveModel.model_rebuild(force=True)

if __name__ == "__main__":
    main()
```

This prints:

```
1000
Current RSS: 159.42 MB
SchemaSerializer count: 3016
SchemaValidator count: 3014
2000
Current RSS: 212.03 MB
SchemaSerializer count: 6016
SchemaValidator count: 6014
3000
Current RSS: 263.62 MB
SchemaSerializer count: 9016
SchemaValidator count: 9014
```

So, the number of  `SchemaSerializer` and `SchemaValidator` objects is ever-increasing.

I think this is specific to recursive definitions. If we remove `"Collection"` and `"BlockGroup"` from the `Block` annotation the issue does not seem to occur.

I've attached the [memalot output](https://github.com/user-attachments/files/23227707/memalot.txt), but I don't know enough about Pydantic implementation details to analyse this properly. One thing that does look a bit suspicious is that memalot can't find referrers of `SchemaValidator` instances. This _possibly_ indicates that these are being kept alive by native code (`pydantic-core`?).

FWIW, here's Cursor's analysis of the memalot report, but obviously take this with a grain of salt (I don't know enough to know whether it's plausible):

Root Cause:

- The memory leak occurs when models with recursive or mutual references are rebuilt multiple times using model_rebuild(force=True). The issue is:
SchemaSerializer objects (Rust objects from pydantic-core) internally reference each other when models have recursive relationships
- When models are rebuilt in sequence (e.g., Collection → BlockGroup → PredictiveModel), the NEW serializers created for early models contain hard-coded references to OLD serializers of later models
- These references are created at the Rust level inside pydantic-core when SchemaSerializer objects are instantiated, not at the Python schema dictionary level
- Python's garbage collector cannot break these cycles because the references exist in Rust code

Example:

After rebuilding all three models once:
- NEW Collection serializer → references → OLD PredictiveModel serializer
- NEW BlockGroup serializer → references → OLD Predic

[... cut by evals/fetch.py ...]

## Comment 2 — 2025-10-30T18:25:55Z — https://github.com/pydantic/pydantic/issues/12446#issuecomment-3469449997

**Following up on @nfergu's excellent analysis:**

  The leak appears to be in pydantic-core's Rust implementation. Investigating `pydantic-core/src/definitions.rs`, I found validators store strong `Arc` references to each other in circular patterns:

  ```rust
  pub struct Definitions<T>(AHashMap<Arc<String>, Definition<T>>);

  struct Definition<T> {
      value: Arc<OnceLock<T>>,  // Strong Arc reference
  }
  ```

  For `Collection` ↔ `BlockGroup`, each validator's `Definitions` holds an `Arc` to the other. Rust's `Arc` has no cycle detection ([by design](https://doc.rust-lang.org/std/sync/struct.Arc.html)), so these may not clean up. As @nfergu observed, Python's GC can't see these references.

  **Potential approach:** I explored adding a mechanism to manually break these cycles in `pydantic-core/src/definitions.rs`:

  ```rust
  impl<T> Definitions<T> {
      pub fn clear(&mut self) {
          self.0.clear();
      }
  }
  ```

  And exposing it via `pydantic-core/src/validators/mod.rs`:

  ```rust
  #[pyclass(frozen)]
  pub struct SchemaValidator {
      definitions: RwLock<Definitions<Arc<CombinedValidator>>>,  // RwLock for interior mutability
      // ...
  }

  impl SchemaValidator {
      pub fn clear_definitions(&self) {
          self.definitions.write().unwrap().clear();
      }
  }
  ```

  This provides infrastructure that *could* break cycles, but **the harder problem is coordination** - determining when and on which models to call `clear_definitions()` from Python without breaking validation or surprising users. I haven't solved that part, and I'm uncertain whether this approach fully addresses the leak.

  There's also a potential issue with `PrebuiltValidator` storing `Py<SchemaValidator>` references. I tried skipping it for recursive schemas but haven't confirmed if it's a significant factor.

  Happy to provide more implementation details if this direction seems promising to maintainers.

  ---

  **Disclosure:** I'm just now wading into Rust, and I had some agentic help with this analysis, but it seemed defensible. Hope this is helpful.

## Comment 3 — 2025-11-10T20:03:49Z — https://github.com/pydantic/pydantic/issues/12446#issuecomment-3513699838

Thanks for looking into this. I can confirm the leak using memray. I'll look into this this week.

## Comment 4 — 2026-01-10T13:29:57Z — https://github.com/pydantic/pydantic/issues/12446#issuecomment-3732773271

> The leak appears to be in pydantic-core's Rust implementation. Investigating pydantic-core/src/definitions.rs, I found validators store strong Arc references to each other in circular patterns:

That was solved in 2023:
- https://github.com/pydantic/pydantic-core/pull/1125

The `DefinitionRef` struct already uses `Weak` references. It looks like this is caused by pydantic-core, like @nfergu said.

When you call `model_rebuild(force=True)` on interconnected models, the rebuilds happen sequentially, not atomically and each model's new validator captures direct references to whatever validators exist _at that moment_ for the other models in the union.

So for the `Collection` ⇒ `BlockGroup` ⇒ `PredictiveModel` rebuild order:

1. `Collection.model_rebuild()` runs first and creates a new `SchemaValidator` for `Collection`
   - `Collection` has `List[Block]` fields where `Block = Union[Collection, BlockGroup, PredictiveModel]`
   - The new validator needs references to validators for `BlockGroup` and `PredictiveModel`
   - ...those haven't been rebuilt yet, so it captures the old validators
2. `BlockGroup.model_rebuild()` runs, creating a new validator, but captures the _old_ `PredictiveModel` validator
3. `PredictiveModel.model_rebuild()` runs

This leaves the new validators holding refs to old validators from previous generations, which prevents GC.

I verified this by tracing `gc.get_referents()`, each rebuild cycle adds ~3 validators that can never be freed because they're referenced by the next generation's validators.

```py
import gc
from typing import Annotated, List, Literal, Union
from pydantic import BaseModel, Field

Block = Annotated[
    Union["Collection", "BlockGroup", "PredictiveModel"],
    Field(discriminator="type"),
]

class PredictiveModel(BaseModel):
    type: Literal["predictive_model"]
    result: str

class BlockGroup(BaseModel):
    type: Literal["block_group"]
    blocks: List[Block] = []

class Collection(BaseModel):
    type: Literal["collection"]
    before_run: List[Block] = []

def get_validator_refs(validator):
    """Get SchemaValidator objects directly referenced by a validator."""
    return [(id(r), r.title) for r in gc.get_referents(validator) 
            if type(r).__name__ == "SchemaValidator"]

# Before rebuild
old_pm_id = id(PredictiveModel.__pydantic_validator__)
print(f"Old PredictiveModel validator: {old_pm_id}")

# Rebuild in typical order
Collection.model_rebuild(force=True)
BlockGroup.model_rebuild(force=True)
PredictiveModel.model_rebuild(force=True)
gc.collect()

# Check what the NEW Collection validator references
print(f"\nNew Collection validator references:")
for vid, title in get_validator_refs(Collection.__pydantic_validator__):
    status = "OLD (leaked!)" if vid == old_pm_id else "current"
    print(f"  {title}: {status}")
```

```
Old PredictiveModel validator: 133327239575536

New Collection validator references:
  PredictiveModel: OLD (leaked!)
```

This appears to be a 2.12.4 regression

```
(repro) louis 🌟 ~/dev/pydantic-arc-cycle-bug/pydantic-arc-cycle-bug/repro $ uv pip install -q pydantic==2.12.3
(repro) louis 🌟 ~/dev/pydantic-arc-cycle-bug/pydantic-arc-cycle-bug/repro $ qp reachable_repro_5_min.py 
Old PredictiveModel validator: 124806113572992

New Collection validator references:
(repro) louis 🌟 ~/dev/pydantic-arc-cycle-bug/pydantic-arc-cycle-bug/repro $ uv pip install -q pydantic==2.12.4
(repro) louis 🌟 ~/dev/pydantic-arc-cycle-bug/pydantic-arc-cycle-bug/repro $ qp reachable_repro_5_min.py 
Old PredictiveModel validator: 128154074134656

New Collection validator references:
  PredictiveModel: OLD (leaked!)
```

- Pydantic 2.12.4 [release notes][release] 

[release]: https://github.com/pydantic/pydantic/releases/tag/v2.12.4

<img width="1244" height="445" alt="Image" src="https://github.com/user-attachments/assets/daf464af-064f-4624-b892-8db58fb5e2e7" />

From what I can see it bisects to pydantic-core [4c9bec8a](https://github.com/pydantic/pydantic-core/commit

[... cut by evals/fetch.py ...]
