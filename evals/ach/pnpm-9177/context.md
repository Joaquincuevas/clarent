# Regression-error in 10.5 for global install with global-bin-dir-configuration

Source: https://github.com/pnpm/pnpm/issues/9177 (opened 2025-02-26T11:08:45Z). Everything below is copied verbatim from the thread, up to 2025-02-27T01:02:30Z (exclusive).

## Issue body

### Verify latest release

- [x] I verified that the issue exists in the latest pnpm release

### pnpm version

_No response_

### Which area(s) of pnpm are affected? (leave empty if unsure)

_No response_

### Link to the code that reproduces this issue or a replay of the bug

_No response_

### Reproduction steps

Failing with latest version 10.5.0:
```bash
docker run -it --rm node:latest /bin/bash
# npm install -g pnpm
# pnpm --version
10.5.0
# pnpm config set global-bin-dir /usr/local/bin
# pnpm install --global gulp-cli
 ERR_PNPM_NO_GLOBAL_BIN_DIR  Unable to find the global bin directory

Run "pnpm setup" to create it automatically, or set the global-bin-dir setting, or the PNPM_HOME env variable. The global bin directory should be in the PATH.
```

Working with previous version 10.4.1:
```bash
docker run -it --rm node:latest /bin/bash
# npm install -g pnpm@10.4
# pnpm --version
10.4.1
# pnpm config set global-bin-dir /usr/local/bin
# pnpm install --global gulp-cli
Done in 1s using pnpm v10.4.1
```


### Describe the Bug

pnpm 10.5.0 ignores the `global-bin-dir`-option set in `.npmrc` and therefore global installations fail.

It works if switching back to 10.4.1.



### Expected Behavior

Global installation of the specified modules in `global-bin-dir`.

### Which Node.js version are you using?

23.8.0

### Which operating systems have you used?

- [ ] macOS
- [ ] Windows
- [x] Linux

### If your OS is a Linux based, which one it is? (Include the version if relevant)

Debian 12

## Comment 1 — 2025-02-26T11:16:04Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684666164

Not sure what changes could cause it: https://github.com/pnpm/pnpm/compare/v10.4.1...v10.5.0

## Comment 2 — 2025-02-26T11:54:56Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684747739

I am not sure why it changed behaviour yet.

However, you should set the config globally, this works:

```
pnpm -g config set global-bin-dir /usr/local/bin
```

## Comment 3 — 2025-02-26T13:13:14Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684924046

I am guessing line 100 of main.ts in this commit:
https://github.com/pnpm/pnpm/commit/b352d2a3427465724de33bf2404c3bf67cbd5f44

because with 
`pnpm install --global gulp-cli`

this
`cliParams.length === 0 `
is FALSE

see: https://github.com/pnpm/pnpm/commit/b352d2a3427465724de33bf2404c3bf67cbd5f44#diff-6e4319c857103e8343412204d22db81a77964d1d4b8fc38cc0245de53e32d438R100

ok, tried it by removing that line ... this is probably NOT what caused the error.

## Comment 4 — 2025-02-26T13:24:59Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2684952011

That change is only related to the `link` command. `install` shouldn't be affected.

## Comment 5 — 2025-02-26T14:44:37Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2685267335

This behavior seems to vary on systems.

```
# docker run -it --rm node:alpine /bin/sh -c 'cd && npm install -g pnpm && pnpm --version && pnpm config set global-bin-dir /usr/local/bin && pnpm install --global gulp-cli && ls /usr/local/bin/gulp'

added 1 package in 4s

1 package is looking for funding
  run `npm fund` for details
npm notice
npm notice New major version of npm available! 10.9.2 -> 11.1.0
npm notice Changelog: https://github.com/npm/cli/releases/tag/v11.1.0
npm notice To update run: npm install -g npm@11.1.0
npm notice
10.5.1
Packages: +80
++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
Progress: resolved 80, reused 0, downloaded 80, added 80, done

/root/.local/share/pnpm/global/5:
+ gulp-cli 3.0.0

Done in 4.5s using pnpm v10.5.1
/usr/local/bin/gulp
```

## Comment 6 — 2025-02-26T15:03:35Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2685337597

Looks like the `cd` makes the difference, if `cd` is omitted it runs in / and not in /root and then it fails:
- Working: `docker run -it --rm node:alpine /bin/sh -c 'cd && npm install -g pnpm && pnpm --version && pnpm config set global-bin-dir /usr/local/bin && pnpm install --global gulp-cli && ls /usr/local/bin/gulp'`
-  Failing: `docker run -it --rm node:alpine /bin/sh -c 'npm install -g pnpm && pnpm --version && pnpm config set global-bin-dir /usr/local/bin && pnpm install --global gulp-cli && ls /usr/local/bin/gulp'`

In 10.4 it is working with and without `cd`:
- `docker run -it --rm node:alpine /bin/sh -c 'npm install -g pnpm@10.4 && pnpm --version && pnpm config set global-bin-dir /usr/local/bin && pnpm install --global gulp-cli && ls /usr/local/bin/gulp'`
- `docker run -it --rm node:alpine /bin/sh -c 'cd && npm install -g pnpm@10.4 && pnpm --version && pnpm config set global-bin-dir /usr/local/bin && pnpm install --global gulp-cli && ls /usr/local/bin/gulp'`

## Comment 7 — 2025-02-26T17:41:00Z — https://github.com/pnpm/pnpm/issues/9177#issuecomment-2685763021

This one's hard to debug since even the locally compiled version of `v10.4.1` produces the same error.
