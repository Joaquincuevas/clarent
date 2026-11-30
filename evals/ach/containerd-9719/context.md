# TaskExit event can be sent for an exec process after TaskExit is sent for the init process

Source: https://github.com/containerd/containerd/issues/9719 (opened 2024-01-31T09:14:42Z). Everything below is copied verbatim from the thread, up to 2024-02-06T14:15:25Z (exclusive).

## Issue body

### Description

When an exec process exits at around the same time as the init process, a `TaskExit` event for the exec process can be sent after the `TaskExit` event for the init process.

When using docker, this causes the client (running `docker exec`) to hang.

### Steps to reproduce the issue

The following test case hangs for me after at most a few iterations:

```
#!/usr/bin/env bash
set -x
while true; do
    d=$((40000 + $RANDOM % 10000))
    ctrid=$(docker run --rm --detach alpine usleep $d)
    docker exec $ctrid true
done
```

The range of the value `d` may need to be adjusted.

### Describe the results you received and expected

Expected: the test case runs infinitely.

Actual: the docker client (`docker exec`) hangs after a few iterations.

TaskExit is sent for the exec process (40004) after the init process (39954):

```
2024-01-31 08:36:37.082622552 +0000 UTC moby /tasks/start {"container_id":"57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e","pid":39954}
2024-01-31 08:36:37.108081891 +0000 UTC moby /tasks/exec-added {"container_id":"57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e","exec_id":"bf5b57cffb8ca1f7aa054e03bf9aa706c265543d14adeed39152c36020e86151"}
2024-01-31 08:36:37.150185466 +0000 UTC moby /tasks/exec-started {"container_id":"57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e","exec_id":"bf5b57cffb8ca1f7aa054e03bf9aa706c265543d14adeed39152c36020e86151","pid":40004}
2024-01-31 08:36:37.151223505 +0000 UTC moby /tasks/exit {"container_id":"57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e","id":"57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e","pid":39954,"exited_at":"2024-01-31T08:36:37.151180595Z"}
2024-01-31 08:36:37.151675639 +0000 UTC moby /tasks/exit {"container_id":"57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e","id":"bf5b57cffb8ca1f7aa054e03bf9aa706c265543d14adeed39152c36020e86151","pid":40004,"exit_status":137,"exited_at":"2024-01-31T08:36:37.151196343Z"}
```

The following errors are seen from `docker`:

```
Jan 31 08:36:37 lima-docker dockerd[37321]: time="2024-01-31T08:36:37.294825280Z" level=error msg="failed to process event" container=57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e error="could not find container 57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e: No such container: 57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e" event=exit event-info="{57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e bf5b57cffb8ca1f7aa054e03bf9aa706c265543d14adeed39152c36020e86151 40004 137 2024-01-31 08:36:37.151196343 +0000 UTC false <nil>}" module=libcontainerd namespace=moby
Jan 31 08:36:37 lima-docker dockerd[37321]: time="2024-01-31T08:36:37.295188596Z" level=error msg="exit event" container=57aab64157c14148b12b9bda4e35588f4d534b50ef78ffab14c7ea280493592e error="no such container" module=libcontainerd namespace=moby process=bf5b57cffb8ca1f7aa054e03bf9aa706c265543d14adeed39152c36020e86151
```

I see no guarantees are made on the ordering of TaskExit for the init process vs TaskExit for execs in `runtime/v2/README.md`.

Is this a bug in containerd, or an omission in the runtime v2 API, or a bug in docker?

### What version of containerd are you using?

containerd containerd.io 1.6.27 a1496014c916f9e62104b33d1bb5bd03b0858e59

### Any other relevant information

Docker version:

```
Client: Docker Engine - Community
 Version:           25.0.0
 API version:       1.44
 Go version:        go1.21.6
 Git commit:        e758fe5
 Built:             Thu Jan 18 17:10:21 2024
 OS/Arch:           linux/arm64
 Context:           default

Server: Docker Engine - Community
 Engine:
  Version:          25.0.1
  API version:      1.44 (minimum version 1.24)
  Go version:       go1.21.6
  Git commit:       71fa3ab
  Built:            Tue Jan 23 23:09:55 2024
  OS/Arch:          linux/arm64
  Experimental:     false
 containerd:
  Version:          1.6.27


[... cut by evals/fetch.py ...]

## Comment 1 — 2024-01-31T12:54:26Z — https://github.com/containerd/containerd/issues/9719#issuecomment-1919050763

Oooh, thanks, I can replicate this (though I to use a lower `d`). I think regardless of exit event order guarantees, we can probably try to harden things on the docker side so that it doesn't break there (or at least not hang), so I'll maybe start by taking a look on that side. However, I guess there's some discussion to be had about event ordering – preserving causality is nice, and makes it easier for downstream users to reason about and appropriately handle these events.

## Comment 2 — 2024-02-05T12:26:11Z — https://github.com/containerd/containerd/issues/9719#issuecomment-1926882264

I've been a bit busy over the last few days, but in the meantime I've confirmed via bisect that https://github.com/containerd/containerd/commit/5cd6210ad055ec3a0fc263fdde382191c52c40ce is at fault (pre-this commit, we just had big locks around exec which were extremely slow whenever we had more than a couple execs starting around the same time). Will look into a fix, and adding some tests around this.

cc @corhere

## Comment 3 — 2024-02-06T00:20:48Z — https://github.com/containerd/containerd/issues/9719#issuecomment-1928552186

I'm more confused than when I started looking. I do not understand how execs are killed when the init process exits. Execs are weird beasts; they have a parent PID of 0 (in the container's pid namespace) just like the container init, making them roots of distinct process trees?! The `ip.KillAll(...)` call inside `handleProcessExit` kills the init process's process group, which would leave the exec process trees untouched. (Proof: if it did, the init process's TaskExit event would always be sent before the TaskExit events of execs because the `handleProcessExit` call handling the init process exit blocks the caller, the `processExits` goroutine, from processing any following exits.) What's killing the execs?

## Comment 4 — 2024-02-06T12:18:48Z — https://github.com/containerd/containerd/issues/9719#issuecomment-1929404262

Yeah, I've been looking and as thoroughly confused as you. However (regardless of _the mystery of who is killing the execs_), since we do consistently receive the exec's exit event in `processExits` before we get the init process's, we should be able to handle it and emit an event for it before we do for the init processes.

From what I've seen, what's currently happening is: since we're forcing the timing to get the exec to start around the same time as the init process exits, the race we're forcing makes it so that the exec exit is always an "**early exit**", which is received around the same time as a "**regular exit**" from the init process, but the way that we handle early exits (let the subscribers know, and then when the subscribers call `handleStarted` we process the early exit) we delay emitting the exec's exit until after the init process's, which causes issues on the other side.

More explicitly:
1. Start init
2. Start exec
3. We receive, in quick succession, exit events for the exec first and the init process
4. `handleStarted` for the exec hasn't been called yet, it's not in `s.running`, so we register it in the subscribers and in the meantime we process the init process exit and emit the exit event for it
5. We eventually call `handleStarted` for the exec, handle things properly, but in the meantime we've reordered events (we received the exit for the exec first, but emit it last)

Even if we change the "exec killing" behavior, we still could run into this situation in cases where the exec is naturally exiting (as an early exit) around the same time as the init process, no? If that's the case, a general solution to this problem needs to involve explicitly delaying emitting the init process's exit if there are execs pending for that container.

----------------------------

Sidenote: right, the execs are probably being reaped by https://github.com/containerd/containerd/blob/main/pkg/sys/reaper/reaper_unix.go via https://github.com/containerd/containerd/blob/2f807b606a58020174e1aecfdec63810201e05bc/cmd/containerd-shim-runc-v2/task/service.go#L86
