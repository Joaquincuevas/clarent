# Regression in map values merging in helm v4

Source: https://github.com/helm/helm/issues/31643 (opened 2025-12-12T13:55:54Z). Everything below is copied verbatim from the thread, up to 2025-12-12T16:25:13Z (exclusive).

## Issue body

### What happened?

Since helm v4, when you define a map in `values.yaml` of your chart then override it in a `values.yaml` with a map containing keys with `null` value, theses keys/values are not added to the map.

### What did you expect to happen?

Keys should be present in the resulting map with null values, as in helm v3.

### How can we reproduce it (as minimally and precisely as possible)?

### With the following chart
chart/Chart.yaml:
```
name: foo
version: 0.0.1
```
chart/templates/foo.yaml:
```
data: {{.Values.data | quote}}
```
chart/values.yaml:
```
data: {}
```
values.yaml:
```
data:
  foo: bar
  baz: ~
```
#### With helm v4
```bash
$ helm version
version.BuildInfo{Version:"v4.0.2", GitCommit:"94659f25033af6eb43fc186c24e6c07b1091800b", GitTreeState:"clean", GoVersion:"go1.25.4", KubeClientVersion:"v1.34"}
$ helm template chart --values values.yaml
---
# Source: foo/templates/foo.yaml
data: "map[foo:bar]"
```

#### With helm v3:
```bash
$ helm version
version.BuildInfo{Version:"v3.19.3", GitCommit:"0707f566a3f4ced24009ef14d67fe0ce69db4be9", GitTreeState:"clean", GoVersion:"go1.24.10"}
$ helm template chart --values values.yaml
---
# Source: chart/templates/foo.yaml
data: "map[baz:<nil> foo:bar]"
```

### With an edited chart/values.yaml file
chart/values.yaml:
```
data: ~
```
#### With helm v4
```bash
$ helm version
version.BuildInfo{Version:"v4.0.2", GitCommit:"94659f25033af6eb43fc186c24e6c07b1091800b", GitTreeState:"clean", GoVersion:"go1.25.4", KubeClientVersion:"v1.34"}
$ helm template chart --values values.yaml
---
# Source: chart/templates/foo.yaml
data: "map[baz:<nil> foo:bar]"
```

### Helm version

<details>

```console
$ helm version
version.BuildInfo{Version:"v4.0.2", GitCommit:"94659f25033af6eb43fc186c24e6c07b1091800b", GitTreeState:"clean", GoVersion:"go1.25.4", KubeClientVersion:"v1.34"}
```
</details>


### Kubernetes version

<details>

```console
$ kubectl version
N/A
```

</details>

## Comment 1 — 2025-12-12T15:09:57Z — https://github.com/helm/helm/issues/31643#issuecomment-3646911709

The change was introduced by https://github.com/helm/helm/pull/30777 fix. I'll take a closer look to see if I can get a fix for it.

## Comment 2 — 2025-12-12T15:41:23Z — https://github.com/helm/helm/issues/31643#issuecomment-3647071301

I think this case needs to work too. I'll update unit tests around this area of code

User values
```
data:
  foo: bar
  baz: ~   # user wants this left as null
```

Chart values
```
data:
  foo: bar
  baz: tree
```

After coalesce
```
data:
  foo: bar
  baz: ~   # user wants this left as null
```
