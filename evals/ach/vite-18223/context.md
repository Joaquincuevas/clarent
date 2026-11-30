# virtual file system is broken in v6

Source: https://github.com/vitejs/vite/issues/18223 (opened 2024-09-28T10:02:35Z). Everything below is copied verbatim from the thread, up to 2024-10-16T01:03:43Z (exclusive).

## Issue body

### Describe the bug

```ts
import { createServer } from 'vite'

const server = await createServer({
  plugins: [
    {
      name: 'virtual-fs',
      resolveId (id) {
        if (id === 'my-virtual-file') {
          return id + '.js'
        }
      },
      load (id) {
        if (id === 'my-virtual-file.js') {
          return 'export default "Hello, world!"'
        }
      }
    }
  ]
})

console.log(await server.ssrLoadModule('my-virtual-file.js'))

await server.close()
```

This is working in v5, but broken in v6.

### Reproduction

https://stackblitz.com/edit/stackblitz-starters-prwdrf?file=index.js

### Steps to reproduce

_No response_

### System Info

```shell
N/A
```


### Used Package Manager

npm

### Logs

_No response_

### Validations

- [X] Follow our [Code of Conduct](https://github.com/vitejs/vite/blob/main/CODE_OF_CONDUCT.md)
- [X] Read the [Contributing Guidelines](https://github.com/vitejs/vite/blob/main/CONTRIBUTING.md).
- [X] Read the [docs](https://vitejs.dev/guide).
- [X] Check that there isn't [already an issue](https://github.com/vitejs/vite/issues) that reports the same bug to avoid creating a duplicate.
- [X] Make sure this is a Vite issue and not a framework-specific issue. For example, if it's a Vue SFC related bug, it should likely be reported to [vuejs/core](https://github.com/vuejs/core) instead.
- [X] Check that this is a concrete bug. For Q&A open a [GitHub Discussion](https://github.com/vitejs/vite/discussions) or join our [Discord Chat Server](https://chat.vitejs.dev/).
- [X] The provided reproduction is a [minimal reproducible example](https://stackoverflow.com/help/minimal-reproducible-example) of the bug.

## Comment 1 — 2024-09-28T10:02:39Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2380588759

<a href='https://stackblitz.com/~/github.com/vitejs/vite/issues/18223?repros=stackblitz-starters-prwdrf'><img src='https://developer.stackblitz.com/img/fix_this_issue_small.svg' alt='Fix this issue in StackBlitz Codeflow' align='left' width='117' height='20'></a> _Start a new pull request in [StackBlitz Codeflow](https://stackblitz.com/~/github.com/vitejs/vite/issues/18223?repros=stackblitz-starters-prwdrf)._

- [**stackblitz-starters-prwdrf** (Open reproduction)](https://stackblitz.com/edit/stackblitz-starters-prwdrf?issueRepo=vitejs/vite&issueNumber=18223)

## Comment 2 — 2024-09-29T02:34:50Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2381077528

I suppose minimal repro is just `load` hook:

```ts
import { createServer } from 'vite';

const server = await createServer({
  plugins: [
    {
      name: 'virtual-fs',
      load(id) {
        if (id === 'my-virtual-file.js') {
          return 'export default "Hello, world!"';
        }
      },
    },
  ],
});

console.log(await server.ssrLoadModule('my-virtual-file.js'));
```

On v5 https://stackblitz.com/edit/stackblitz-starters-cr4to5?file=index.js

```
{ default: 'Hello, world!', [Symbol(Symbol.toStringTag)]: 'Module' }
```

On v6 https://stackblitz.com/edit/stackblitz-starters-asgtkf?file=index.js

```
Error: [vite] cannot find entry point module 'my-virtual-file.js'.
    at async ModuleLoader.import (https://stackblitzstartersasgtkf-wdbx.w-credentialless-staticblitz.com/builtins.ddb8d84d.js:154:2688)
```

## Comment 3 — 2024-10-03T06:51:11Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2390654019

I don't see why this even worked before, to be honest. The `my-virtual-file.js` in the reproduction is the resolved ID, not the user ID that would be used in an import. For example, this fails in Vite 5 and Vite 6:

```ts
import 'my-virtual-file.js'
```

Reproduction: https://stackblitz.com/edit/stackblitz-starters-a9fxsa?file=actual-fs.js,index.js

This however works as intended (if you provide `resolveId` hook like in the reproduction):

```ts
import 'my-virtual-file'
```

I'd say making the entry point work the same way as the `import` is a bug fix.

## Comment 4 — 2024-10-05T07:30:24Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2394964766

Interesting, Vite 6's behavior looks legitimate to me. 

@himself65 Do you have any reason to do `server.ssrLoadModule('my-virtual-file.js')` instead of `server.ssrLoadModule('my-virtual-file')`. It looks like a simply typo to me and I don't think this change would be a blocker anyways, so I'll close this issue for now.

## Comment 5 — 2024-10-05T19:42:09Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2395169835

yes, in waku we build on top of vite, and we have a file import , when user not provided we will make a fake one. So in this case we wanna ts/js/tsx

## Comment 6 — 2024-10-06T02:38:57Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2395267137

> yes, in waku we build on top of vite, and we have a file import , when user not provided we will make a fake one. So in this case we wanna ts/js/tsx

@himself65 Are you saying Vite 5 behavior is required for your use case? I cannot tell from your initial reproduction, so it would be great if you can elaborate it further. Maybe this plugin? https://github.com/dai-shi/waku/blob/711be51c02eac6a767fe5651fae6d6417d0679f8/packages/waku/src/lib/plugins/vite-plugin-rsc-managed.ts#L40

## Comment 7 — 2024-10-06T03:25:12Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2395276429

yes

## Comment 8 — 2024-10-06T09:08:01Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2395359283

Probably your reproduction was misleading and the issue might be more like this scenario:

```ts
ssrLoadModule("/abs-path-to/entries")
plugin.resolveId: "/abs-path-to/entries" --> "/abs-path-to/entries.jsx"
plugin.load:      "/abs-path-to/entries.jsx" --> ...virtual content...
```

On Vite 6, `resolveId` is called differently and maybe that's causing an issue.

- Vite 5 https://stackblitz.com/edit/stackblitz-starters-amncz3?file=index.js

```ts
❯ node index.js
[resolveId] { id: '/home/projects/stackblitz-starters-prwdrf/entries' }
{ default: 'Hello, world!', [Symbol(Symbol.toStringTag)]: 'Module' }
```

- Vite 6 https://stackblitz.com/edit/stackblitz-starters-hb6a1z?file=index.js

```ts
❯ node index.js
[resolveId] { id: '/home/projects/stackblitz-starters-prwdrf/entries' }
[resolveId] { id: '/entries' }
5:52:39 PM [vite] (ssr) Error when evaluating SSR module /home/projects/stackblitz-starters-prwdrf/entries:
|- Error: [vite] cannot find entry point module '/entries'.
    at fetchModule (file:///home/projects/stackblitz-starters-prwdrf/node_modules/vite/dist/node/chunks/dep-BHXIdTzn.js:66013:13)
```

This seems like an odd case, but not sure. Let me re-open the issue for now.

## Comment 9 — 2024-10-07T08:51:48Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2396312829

@himself65 I haven't look into the issue, but I would probably try this to provide "optionally virtual entry" from plugin: https://stackblitz.com/edit/stackblitz-starters-t9hvyx?file=index.js

## Comment 10 — 2024-10-12T03:48:40Z — https://github.com/vitejs/vite/issues/18223#issuecomment-2408337461

im not sure the best practice here, entries file is possible to be virtual or real file. I feel the logic is broken after we add `virtual:` as prefix
