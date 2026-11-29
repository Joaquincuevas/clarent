# asyncio.Server.wait_closed() appears to hang indefinitely in 3.12.0a7

Source: https://github.com/python/cpython/issues/104344 (opened 2023-05-09T23:21:15Z). Everything below is copied verbatim from the thread, up to 2023-05-10T14:57:14Z (exclusive).

## Issue body

# Bug report

I have some code in the [qemu.qmp package](https://pypi.org/project/qemu.qmp/) that appears to work correctly in Python 3.6 (RIP~) through to Python 3.11. I've started testing against 3.12 and I'm finding that waiting on `asyncio.Server.wait_closed()` is creating a deadlock/hang.

Here's a minimal-ish reproducer:

```py
#!/usr/bin/env python3
import asyncio

async def cause_problems():
    accepted = asyncio.Event()

    async def _incoming(reader, writer):
        print("entered _incoming")
        print("signaling outer context; we accepted a client")
        accepted.set()
        print("left _incoming")

    print("starting server")
    server = await asyncio.start_unix_server(
        _incoming,
        path="problems.sock",
        backlog=1,
    )
    print("created server; waiting on a client")
    await accepted.wait()
    print("got a client")

    print("closing server")
    server.close()
    print("issued close()")
    await server.wait_closed()
    print("finished waiting on server to close")


if __name__ == '__main__':
    asyncio.run(cause_problems())
```

You can test a simple connection using whatever you'd like; `socat` works to trigger the accept code, e.g. from the same directory that you run the above code, try:

```sh
socat UNIX-CONNECT:problems.sock stdout
```

Here's what happens in python 3.11.3
```
jsnow@scv ~> python3.11 hang.py 
starting server
created server; waiting on a client
entered _incoming
signaling outer context; we accepted a client
left _incoming
got a client
closing server
issued close()
finished waiting on server to close
```

And here's 3.12.0a7:
```
jsnow@scv ~> python3.12 hang.py
starting server
created server; waiting on a client
entered _incoming
signaling outer context; we accepted a client
left _incoming
got a client
closing server
issued close()
```

When I issue ^C, we get this traceback:

```
^CTraceback (most recent call last):
  File "/usr/lib64/python3.12/asyncio/runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib64/python3.12/asyncio/base_events.py", line 664, in run_until_complete
    return future.result()
           ^^^^^^^^^^^^^^^
  File "/home/jsnow/hang2.py", line 26, in cause_problems
    await server.wait_closed()
  File "/usr/lib64/python3.12/asyncio/base_events.py", line 384, in wait_closed
    await waiter
asyncio.exceptions.CancelledError

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/home/jsnow/hang2.py", line 31, in <module>
    asyncio.run(cause_problems())
  File "/usr/lib64/python3.12/asyncio/runners.py", line 194, in run
    return runner.run(main)
           ^^^^^^^^^^^^^^^^
  File "/usr/lib64/python3.12/asyncio/runners.py", line 123, in run
    raise KeyboardInterrupt()
KeyboardInterrupt
```


# Your environment

- Python 3.12.0a7 (as packaged on Fedora 37)
- `Linux 6.2.12-200.fc37.x86_64 #1 SMP PREEMPT_DYNAMIC Thu Apr 20 23:38:29 UTC 2023`
- Tested on CPython 3.6 through 3.12 as available on Fedora 37. Works on 3.6, 3.7, 3.8, 3.9, 3.10 and 3.11 but fails on the 3.12 alpha package.

## Comment 1 — 2023-05-10T10:35:07Z — https://github.com/python/cpython/issues/104344#issuecomment-1541897759

Why aren't you closing the writer in `_incoming`? That fixes the problem for me and is bug in your code.

## Comment 2 — 2023-05-10T14:01:21Z — https://github.com/python/cpython/issues/104344#issuecomment-1542271038

For python 3.6 through 3.11 you don't have to close the writer to stop the server: you can accept a single peer, stop the server, and continue communicating with the peer.

## Comment 3 — 2023-05-10T14:43:28Z — https://github.com/python/cpython/issues/104344#issuecomment-1542330366

So something like this?

```python
#!/usr/bin/env python3
import asyncio

async def cause_problems():
    accepted = asyncio.Queue()

    async def _incoming(reader, writer):
        print("entered _incoming")
        print("signaling outer context; we accepted a client")
        await accepted.put((reader, writer))
        print("left _incoming")

    print("starting server")
    server = await asyncio.start_unix_server(
        _incoming,
        path="problems.sock",
        backlog=1,
    )
    print("created server; waiting on a client")
    reader, writer = await accepted.get()
    print("got a client")

    print("closing server")
    server.close()
    print("issued close()")
    await server.wait_closed()
    writer.write(b"finished waiting on server to close\n")


if __name__ == '__main__':
    asyncio.run(cause_problems())
```

Indeed the docs don't say that `Server.wait_closed()` waits for all writers (and I don't see why it would).
