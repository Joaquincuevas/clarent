# pnpm 10.33.1 freeze on install

Source: https://github.com/pnpm/pnpm/issues/11337 (opened 2026-04-22T11:27:06Z). Everything below is copied verbatim from the thread, up to 2026-04-23T10:16:09Z (exclusive).

## Issue body

### Verify latest release

- [x] I verified that the issue exists in the latest pnpm release

### pnpm version

10.33.1

### Which area(s) of pnpm are affected? (leave empty if unsure)

CLI

### Link to the code that reproduces this issue or a replay of the bug

_No response_

### Reproduction steps

Installation of pnpm

- `RUN npm install -g pnpm@10.33.0` => ✅
- `RUN npm install -g pnpm@10.33.1` => ❌ Freezes and consumes a lot of CPU
- from sources => ✅ (🤯it makes me crazy)
```
RUN git clone --depth 1 --branch v10.33.1 https://github.com/pnpm/pnpm.git /opt/pnpm-src && \
    npm install -g pnpm@10.33.0 && \
    cd /opt/pnpm-src && \
    pnpm install --config.strict-dep-builds=false && \
    pnpm --filter=pnpm run compile && \
    npm uninstall -g pnpm && \
    printf '#!/bin/sh\nexec node /opt/pnpm-src/pnpm/dist/pnpm.cjs "$@"\n' > /usr/local/bin/pnpm && \
    chmod +x /usr/local/bin/pnpm && \
    pnpm --version
```
- from sources with specific commit of the 10.33.1 release, found on NPM => ✅
```
ARG PNPM_COMMIT=89e3ac52499208440130506106280a63756d3534
RUN git init /opt/pnpm-src && \
    cd /opt/pnpm-src && \
    git remote add origin https://github.com/pnpm/pnpm.git && \
    git fetch --depth 1 origin ${PNPM_COMMIT} && \
    git checkout FETCH_HEAD && \
    npm install -g pnpm@10.33.0 && \
    pnpm install --config.strict-dep-builds=false && \
    pnpm --filter=pnpm run compile && \
    npm uninstall -g pnpm && \
    printf '#!/bin/sh\nexec node /opt/pnpm-src/pnpm/dist/pnpm.cjs "$@"\n' > /usr/local/bin/pnpm && \
    chmod +x /usr/local/bin/pnpm && \
    pnpm --version
```

### Describe the Bug

I installed pnpm in Dockerfile with 

```
RUN npm install -g pnpm
```

It starts to freeze all my Docker build. I can make it rework by changing with

```
RUN npm install -g pnpm@10.33.0
```


### Expected Behavior

Pnpm install works

### Which Node.js version are you using?

v24.14.1

### Which operating systems have you used?

- [x] macOS
- [ ] Windows
- [x] Linux

### If your OS is a Linux based, which one it is? (Include the version if relevant)

_No response_

## Comment 1 — 2026-04-22T12:57:05Z — https://github.com/pnpm/pnpm/issues/11337#issuecomment-4296382440

A few asks to narrow this down:

1. **Try v11:** does `npm install -g pnpm@11.0.0-rc.5` reproduce the freeze in the same Dockerfile?

2. **Pin the bundled dep versions in your source build.** The npm-published `pnpm@10.33.1` tarball bundles slightly different versions of a few deps than what a fresh source build resolves — notably picomatch (4.0.3 → 4.0.4), brace-expansion (2.0.2 → 2.1.0), tar (7.5.12 → 7.5.13), tinyglobby (0.2.15 → 0.2.16). In `/opt/pnpm-src/pnpm-workspace.yaml`, add these under the existing `overrides:` block:

   ```yaml
   overrides:
     # ...existing entries...
     picomatch: 4.0.4
     brace-expansion: 2.1.0
     tar: 7.5.13
     tinyglobby: 0.2.16
   ```

   Then re-run your source build. If it now freezes, we know it's one of those deps (remove them one by one to narrow further). If it still works, the difference is something else in the publish pipeline and I'll need to dig deeper.

3. **Share the actual freezing step.** The `RUN npm install -g pnpm@10.33.1` line doesn't execute any pnpm code on its own — the published tarball has no install scripts and its runtime deps are pre-bundled. So the freeze is almost certainly on a later step. Could you share the Dockerfile lines that come after, plus the `pnpm-workspace.yaml` `packages:` entries and the `files` arrays from the package.json files of the project being installed? Those are the user-supplied inputs that reach picomatch via tinyglobby/micromatch during install.

FWIW I fuzzed picomatch 4.0.4 and it does still have ReDoS on patterns like `+(a)+(a)+(a)+(a)+(a)+(a)+(a)+(a)+(a)+(a)` against a long non-matching input (100% CPU, no forward progress) — but picomatch 4.0.3 has the same vulnerability, so unless 10.33.1 introduced a new code path that feeds such a pattern, that's probably not the regression either. Still worth keeping in mind when looking at your patterns.

## Comment 2 — 2026-04-22T19:26:48Z — https://github.com/pnpm/pnpm/issues/11337#issuecomment-4299319508

Hello @zkochan,

Thank you a lot about you dedicated answer and your help for the investigation. Clear instructions help!

First of all, I heard that a teammate met the same issue with `10.33.1` and our main branch that worked well. So the issue is on two computers, on Github Actions and with stable branch. I convinced there is an issue ^^
It is exclusively in Docker build as I can install dependencies on my computer (MacOS)

1. No `pnpm@11.0.0-rc.5` did not reproduce. It passed. Also `pnpm@11.0.0-rc.4`, `pnpm@11.0.0-rc.3`, `pnpm@11.0.0-rc.0` passed. `pnpm@10.33.1` fails.

2. I copied following inside the `pnpm-workspace.yaml` of the project 
```
overrides:
  # ...existing entries...
  picomatch: 4.0.4
  brace-expansion: 2.1.0
  tar: 7.5.13
  tinyglobby: 0.2.16
```
Then, `pnpm install` and build the docker image. It does not work.

I did the same with, without a better result
```
overrides:
  picomatch: 4.0.3
  brace-expansion: 2.0.2
  tar: 7.5.12
  tinyglobby: 0.2.15
```

3. Here is the Dockerfile
```
FROM node:24-trixie-slim@sha256:9707cd4542f400df5078df04f9652a272429112f15202d22b5b8bdd148df494f AS runner

ARG APP_NAME
ARG COMMIT
ARG VERSION

ENV HOME=/home/node

RUN apt-get update && apt-get install -y --no-install-recommends \
  ca-certificates \
  libcurl4t64 \
  && rm -rf /var/lib/apt/lists/*




FROM node:24-trixie-slim@sha256:9707cd4542f400df5078df04f9652a272429112f15202d22b5b8bdd148df494f AS builder

ARG APP_NAME
ARG COMMIT
ARG NPM_TOKEN
ARG VERSION

ENV HOME=/home/node
ENV NPM_CONFIG_LOGLEVEL=warn

RUN apt-get update && apt-get install -y \
  build-essential \
  ca-certificates \
  libcurl4-openssl-dev \
  # for debug purposes
  jq \
  curl \
  # for some private dependencies
  git \
  # for pulsar lib
  python3

RUN npm i -g pnpm@10.33.1 ⚠️ <= here putting 10.33.0 works

RUN git config --system --add url."https://github.com/".insteadOf "git@github.com:" && \
    git config --system --add url."https://github.com/".insteadOf "ssh://git@github.com/" && \
    git config --system --add url."https://github.com/".insteadOf "git+ssh://git@github.com/"

WORKDIR $HOME

RUN curl -L -o /usr/local/bin/dumb-init https://github.com/Yelp/dumb-init/releases/download/v1.2.2/dumb-init_1.2.2_amd64
RUN chmod +x /usr/local/bin/dumb-init

RUN echo "//registry.npmjs.org/:_authToken=${NPM_TOKEN}" > "${HOME}/.npmrc"

COPY . .

RUN pnpm install --frozen-lockfile && \ ⚠️ <= Installation is the freezing step
    pnpm --filter=${APP_NAME} build && \
    pnpm --filter=${APP_NAME} --prod deploy ./deployment-production
```

## Comment 3 — 2026-04-22T20:10:46Z — https://github.com/pnpm/pnpm/issues/11337#issuecomment-4299585572

The only reason I can think of is the update to the dependencies. Make sure the overrides are added to pnpm-workspace.yaml, maybe even pnpm/package.json, then rerun install and then rebuild the pnpm bundle.

## Comment 4 — 2026-04-23T08:53:01Z — https://github.com/pnpm/pnpm/issues/11337#issuecomment-4303049698

Hey @zkochan,

With the fresh mind, I did another tests. I did a lot of test but the final point is... I have a reproduced test for you! I guess the bug comes from the `packageManager` key in package.json — I have no idea why it happened. Maybe you would have an idea?

This is the example:

```dockerfile
FROM node:25

RUN npm i -g pnpm@10.33.1

# HERE IT REPRODUCES THE ISSUE
# Keep only one of both line uncommented
# 1) The following line does NOT work
RUN echo '{"packageManager": "pnpm@10.33.0"}' > package.json
# 2) The following line does work
# RUN echo '{"packageManager": "pnpm@10.33.1"}' > package.json

RUN echo '' > pnpm-workspace.yaml

RUN pnpm -v
```

Have fun! :D
