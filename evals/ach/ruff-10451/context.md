# F821 false-positive for SQLAlchemy mappings with not yet declared classes

Source: https://github.com/astral-sh/ruff/issues/10451 (opened 2024-03-18T09:15:55Z). Everything below is copied verbatim from the thread, up to 2024-03-18T17:36:12Z (exclusive).

## Issue body

The described behavior happens since 0.3.3. It might be related to https://github.com/astral-sh/ruff/issues/10340

It is triggered throughout my SQLAlchemy models in cases where a model is not defined yet while used in  a type annotation

Minimal repro:

```python
from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase, Mapped


class Base(DeclarativeBase):
    some_mapping: Mapped[list[Bar]] | None = None # F821 Undefined name `Bar`
    simplified: list[Bar] | None = None # F821 Undefined name `Bar`


class Bar:
    pass
```

I can only trigger the error when inheriting from `DeclarativeBase`. Without this inheritance or when inheriting from another class, things are fine.

## Comment 1 — 2024-03-18T16:28:01Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004384621

Hi! I can't reproduce your error locally or in the Ruff playground: https://play.ruff.rs/1f9ab24b-394d-46c3-923a-ecf866705693

Can you paste a snippet that reproduces the error in the Ruff playground?

## Comment 2 — 2024-03-18T16:54:59Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004448501

Does the playground have a real installation of `SQLAlchemy`?

I can only reproduce it locally with the actual `sqlalchemy.orm.DeclarativeBase`. Other classes as a base class are fine.

## Comment 3 — 2024-03-18T16:56:22Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004451289

I don't _think_ it should matter from Ruff's perspective whether `sqlalchemy` is installed into a Python environment or not, but let me check that :-)

## Comment 4 — 2024-03-18T17:03:57Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004467932

I can't reproduce locally with SQLAlchemy installed either.

Does it still reproduce for you after running `ruff clean`?

## Comment 5 — 2024-03-18T17:06:28Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004475692

We are also hitting this issue in this project: https://github.com/arista-netdevops-community/anta

If you install the project locally with 0.3.3 you should see a bunch of F821 errors:

```bash
(.anta-dev) ~/git_projects/anta (main ✗) ruff check 
anta/models.py:273:27: F821 Undefined name `ResultOverwrite`
anta/models.py:274:18: F821 Undefined name `Filters`
anta/tests/bfd.py:40:25: F821 Undefined name `BFDPeer`
anta/tests/bfd.py:93:25: F821 Undefined name `BFDPeer`
anta/tests/connectivity.py:35:21: F821 Undefined name `Host`
anta/tests/connectivity.py:94:25: F821 Undefined name `Neighbor`
anta/tests/interfaces.py:176:26: F821 Undefined name `InterfaceState`
anta/tests/interfaces.py:535:26: F821 Undefined name `InterfaceDetail`
anta/tests/routing/bgp.py:175:32: F821 Undefined name `BgpAfi`
anta/tests/routing/bgp.py:285:32: F821 Undefined name `BgpAfi`
anta/tests/routing/bgp.py:397:32: F821 Undefined name `BgpAfi`
anta/tests/routing/bgp.py:509:25: F821 Undefined name `BgpNeighbor`
anta/tests/routing/bgp.py:581:25: F821 Undefined name `BgpPeer`
anta/tests/routing/bgp.py:653:25: F821 Undefined name `BgpPeer`
anta/tests/routing/bgp.py:719:25: F821 Undefined name `BgpPeer`
anta/tests/routing/bgp.py:785:25: F821 Undefined name `BgpPeer`
anta/tests/routing/bgp.py:846:31: F821 Undefined name `VxlanEndpoint`
anta/tests/routing/bgp.py:909:25: F821 Undefined name `BgpPeer`
anta/tests/routing/bgp.py:968:25: F821 Undefined name `BgpPeer`
anta/tests/security.py:303:28: F821 Undefined name `APISSLCertificate`
anta/tests/security.py:462:33: F821 Undefined name `IPv4ACL`
anta/tests/security.py:471:27: F821 Undefined name `IPv4ACLEntry`
anta/tests/services.py:106:27: F821 Undefined name `DnsServer`
anta/tests/services.py:159:23: F821 Undefined name `ErrDisableReason`
Found 24 errors.
```


Thanks

## Comment 6 — 2024-03-18T17:30:53Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004529813

I also can't reproduce this in the playground, but I can reproduce by running `cargo run check anta/anta/models.py --select F821 -n` locally.

## Comment 7 — 2024-03-18T17:31:25Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004530542

(I can't reproduce by running locally over the originating snippet.)

## Comment 8 — 2024-03-18T17:35:01Z — https://github.com/astral-sh/ruff/issues/10451#issuecomment-2004537733

This reproduces:

```python
from __future__ import annotations

from pydantic import BaseModel

 
class Input(BaseModel):

    result_overwrite: ResultOverwrite | None = None
    filters: Filters | None = None

    class ResultOverwrite(BaseModel):
        ...

    class Filters(BaseModel):
        ...

```
