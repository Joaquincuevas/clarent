# Regression: Helm 3.18.6 fails during schema validation with `no URLLoader registered`

Source: https://github.com/helm/helm/issues/31170 (opened 2025-08-20T14:29:12Z). Everything below is copied verbatim from the thread, up to 2025-09-04T13:12:58Z (exclusive).

## Issue body

### What happened?

```console
$ helm template ./mychart
02:33:45  Error: values don't meet the specifications of the schema(s) in the following chart(s):
02:33:45  dependency-a:
02:33:45  failing loading "urn:example:helm:schemas:v1:helm-schema-validation-conditions:v1/helmSchemaValidation-true": no URLLoader registered for "urn:example:helm:schemas:v1:helm-schema-validation-conditions:v1/helmSchemaValidation-true"
```

### What did you expect to happen?

To work as it did in 3.18.4. 3.18.5 did not work because of [this](https://github.com/helm/helm/issues/31136).

### How can we reproduce it (as minimally and precisely as possible)?

I haven't built a minimal reproduction yet, and the chart is private.

### Helm version

```console
$ helm version
v3.18.6+gb76a950
```

### Kubernetes version

N/A

## Comment 1 — 2025-08-26T13:17:18Z — https://github.com/helm/helm/issues/31170#issuecomment-3224145316

Maybe caused by this change?
https://github.com/helm/helm/commit/b9180e674fccb57e6ea6934ed7deb4448a3c9ddb

## Comment 2 — 2025-09-02T14:48:17Z — https://github.com/helm/helm/issues/31170#issuecomment-3245674664

Same error for me, seen in helm 3.18.6 and 3.18.5.

While the 3.18.4 is working fine.
