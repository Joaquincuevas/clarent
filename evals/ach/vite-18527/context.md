# 6.0.0-beta.7 regression, browser does not open with "spawn EBADF" error

Source: https://github.com/vitejs/vite/issues/18527 (opened 2024-10-31T01:46:31Z). Everything below is copied verbatim from the thread, up to 2024-10-31T16:54:42Z (exclusive).

## Issue body

### Describe the bug

Starting with Vite 6.0.0-beta.7, the browser intermittently no longer opens when running "vite".

The console includes the following error:

```
Re-optimizing dependencies because lockfile has changed
Re-optimizing dependencies because lockfile has changed (x2)

  VITE v6.0.0-beta.7  ready in 10514 ms

  ➜  Local:   https://localhost:3000/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help

Error: spawn EBADF
    at ChildProcess.spawn (node:internal/child_process:421:11)
    at Object.spawn (node:child_process:762:9)
    at baseOpen (file:///.../node_modules/vite/dist/node/chunks/dep-Vd7gFLqj.js:27331:34)
    at open (file:///.../node_modules/vite/dist/node/chunks/dep-Vd7gFLqj.js:27358:9)
    at file:///.../node_modules/vite/dist/node/chunks/dep-Vd7gFLqj.js:28212:7
    at new Promise (<anonymous>)
    at startBrowserProcess (file:///.../node_modules/vite/dist/node/chunks/dep-Vd7gFLqj.js:28211:5)
```

--

### Conditions 

This bug is intermittent and making a small reproducible case is difficult:

- It only occurs apparently on a large codebase
- It is more likely to occur the more `optimizeDeps.include` is used in the config
- It only occurs when yarn.lock was modified, forcing dependencies re-optimization

--

### Details about the crash

The crash is a synchronous crash on `exec` and `spawn` calls such as this one:
https://github.com/vitejs/vite/blob/main/packages/vite/src/node/server/openBrowser.ts#L144

What is peculiar is that the callback of "exec" is never called. The exec call is throwing.

```
function execAsync(command, options) {
  return new Promise((resolve, reject) => {
    console.log('exec is being called with', JSON.stringify({command, options}));
    try {
      exec(command, options, (error, stdout) => {
	console.log('exec callback called');
        if (error) {
          reject(error);
        } else {
          resolve(stdout.toString());
        }
      });
    } catch (e) {
      console.log('exec did throw');
      throw e;
    }
    console.log('exec was called');
  });
}
```

Result:
```
exec is being called with {"command":"ps cax"}
exec did throw
```

--

### The regression commit

I ran a git bisect on the Vite repo and identified the following commit as the source for the regression:

[feat!: update to chokidar v4](https://github.com/vitejs/vite/commit/192d555f88bba7576e8a40cc027e8a11e006079c)

Because the bug is intermittent, the above finding is not guaranteed to be reliable, although I did re-run enough time to have a relatively high level of confidence in the finding.

--

I am very sorry for not providing a reproducible case. I was not able to create one but felt the above was likely still precise enough to be valuable information (particularly the git bisect).

This bug seems to be a scalability issue that is more likely to happen in large codebases where a lot of dependencies need to go through optimizeDeps.

The way node.js internal utils are crashing also seems indicative of a larger issue (e.g. is chokidar used in a manner that saturates node.js somehow?) which could potentially manifest in other ways and cause additional bugs elsewhere...

### Reproduction

-

### Steps to reproduce

Intermittent, to increase the chances of reproducing:

1. Test on a very large codebase
2. Use a configuration that is demanding on optimizeDeps such as the following:

```
  environments: {
    client: {
      optimizeDeps: {
        include: ['lodash/*']
      },
    },
    ssr: {
      optimizeDeps: {
        include: ['lodash/*']
      },
      resolve: {
        noExternal: [/lodash\//]
      }
    }
  }
```

To reproduce:

1. Edit yarn.lock (to trigger a re-optimization on next Vite run)
2. Run vite


### System Info

```shell
System:
    OS: macOS 15.1
    CPU: (10) arm64 Apple M2 Pro
    Memory: 2.59 GB / 32.00 GB
    Shell: 5.9 - /bin/zsh
  Binaries:
    Node: 20.17.0 - ~/.nvm/versions/node/v20.17.0/bin/node
    Yarn: 4.1.0 - ~/.nvm/versions/node/v20.17.0/bin

[... cut by evals/fetch.py ...]

## Comment 1 — 2024-10-31T02:10:31Z — https://github.com/vitejs/vite/issues/18527#issuecomment-2448878020

Does it work if you set `server.watch.usePolling: true`?

## Comment 2 — 2024-10-31T03:27:19Z — https://github.com/vitejs/vite/issues/18527#issuecomment-2448943951

I just tested and yes, `server.watch.usePolling: true` does seem to be one workaround for the issue. 

Tested six attempts, three with and three without.

## Comment 3 — 2024-10-31T03:54:07Z — https://github.com/vitejs/vite/issues/18527#issuecomment-2448963633

chokidar v4 stopped using the `fsevents` package for macos and uses `fs.watch` provided by Node.js instead. `usePolling` option tells chokidar to use `fs.watchFile`. So it seems it's caused by `fs.watch` somehow.

Does it work if you increase the file descriptor limit? I'm thinking whether `fs.watch` uses more file descriptors than `fsevents` and that is causing the problem..

## Comment 4 — 2024-10-31T09:24:37Z — https://github.com/vitejs/vite/issues/18527#issuecomment-2449403342

Yeah it does seem like a node issue. I wonder if using node 22 helps a bit. To workaround this, perhaps we can also do a retry for the exec if it fails with this error, but it looks like it could affect other code that calls exec too.

## Comment 5 — 2024-10-31T13:28:07Z — https://github.com/vitejs/vite/issues/18527#issuecomment-2449844527

### Increasing ulimit

> Does it work if you increase the file descriptor limit?

Unless I'm doing it wrong, this didn't seem to help.

Default ulimit:
```
ulimit -n
256
```

I did override it like this, and the issue persisted:
```
ulimit -n 65536
ulimit -n
65536
```

--

### Node v22

> I wonder if using node 22 helps a bit

Just switched to v22 with nvm, it didn't seem to make a difference.

--

### Retrying

> To workaround this, perhaps we can also do a retry for the exec if it fails with this error, but it looks like it could affect other code that calls exec too.

At a first glance, this doesn't seem to be possible. The current crash is already a crashing spawn that's a fallback to a crashing exec. It appears like any call to exec or spawn anywhere would be affected. 

I've also just tested an async spawn, 10s after the first crash, and it does crash again.

```
try {
  const subprocess = childProcess.spawn(command, cliArguments, childProcessOptions);
} catch(e) {
  setTimeout(() => {
    console.log('Trying again');
    childProcess.spawn(command, cliArguments, childProcessOptions);
  }, 10000);
  throw e
}
```
```
Trying again
node:internal/child_process:420
    throw new ErrnoException(err, 'spawn');
    ^

Error: spawn EBADF
    at ChildProcess.spawn (node:internal/child_process:420:11)
    at Object.spawn (node:child_process:759:9)
    at Timeout._onTimeout (file:///.../node_modules/vite/dist/node/chunks/dep-Vd7gFLqj.js:27365:18)
    at listOnTimeout (node:internal/timers:594:17)
    at process.processTimers (node:internal/timers:529:7) {
  errno: -9,
  code: 'EBADF',
  syscall: 'spawn'
}

Node.js v22.11.0

 >  NX   Command failed with exit code 1: vite
```

--

### Number of fs.watch calls

To provide extra information, I wrapped the `fs.watch` call in `createFsWatchInstance` in the `dep-Vd7gFLqj.js` chunk to see how many concurrent fs.watch were active.

At the moment the crash is happening, we have around 16723! 

And as I navigate around in the app, the number slowly increases to 17268. But seems relatively stable. It does not increase further when reaching twice for the same modules from the dev server.

On the surface, all files being watched seem appropriate. Only 20-30 files at the root of the repo could be skipped, otherwise watched files are all typescript files that are part of the app. Nothing in node_modules is being watched.

--
