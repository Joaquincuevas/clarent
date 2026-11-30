# [Windows] containerd >= 1.7.2 can't pass nerdctl CI: `hcsshim::PrepareLayer failed in Win32: The parameter is incorrect. (0x57)`

Source: https://github.com/containerd/containerd/issues/8891 (opened 2023-07-30T11:55:59Z). Everything below is copied verbatim from the thread, up to 2023-08-01T08:28:39Z (exclusive).

## Issue body

containerd >= [1.7.2](https://github.com/containerd/containerd/releases/tag/v1.7.2) can't pass nerdctl CI (Windows) due to `hcsshim::PrepareLayer failed in Win32: The parameter is incorrect. (0x57)`:
```
...
        time="2023-07-30T11:49:29Z" level=fatal msg="failed to prepare layer C:\\ProgramData\\containerd\\root\\io.containerd.snapshotter.v1.windows\\snapshots\\16: hcsshim::PrepareLayer failed in Win32: The parameter is incorrect. (0x57)"
--- FAIL: TestInspectProcessContainerContainsLabel (15.63s)
=== RUN   TestInspectHyperVContainerContainsLabel
    container_inspect_windows_test.go:43: HyperV is not enabled, skipping test
--- SKIP: TestInspectHyperVContainerContainsLabel (0.00s)
=== RUN   TestListProcessContainer
    container_list_windows_test.go:77: assertion failed: res.ExitCode is not exitCode: time="2023-07-30T11:49:30Z" level=fatal msg="failed to prepare layer C:\\ProgramData\\containerd\\root\\io.containerd.snapshotter.v1.windows\\snapshots\\17: hcsshim::PrepareLayer failed in Win32: The parameter is incorrect. (0x57)"
--- FAIL: TestListProcessContainer (0.56s)
```
- https://github.com/containerd/nerdctl/pull/2402

- - -

Likely to be a regression in:
- https://github.com/containerd/containerd/pull/8616

## Comment 1 — 2023-07-30T12:12:57Z — https://github.com/containerd/containerd/issues/8891#issuecomment-1657123963

Looking into it ASAP

## Comment 2 — 2023-07-31T12:59:50Z — https://github.com/containerd/containerd/issues/8891#issuecomment-1658327801

I tried to run the failing test isolated on my Windows Server 2022 (ltsc2022) test machine. The results are as follows:

```powershell
PS C:\Users\Administrator\dev\nerdctl> git show --oneline -s
b33a58f (HEAD -> main, tag: v1.5.0, origin/main, origin/HEAD) Merge pull request #2404 from gemini-platform/fix-tracker
PS C:\Users\Administrator\dev\nerdctl> containerd -version
containerd github.com/containerd/containerd v1.7.3 7880925980b188f4c97b462f709d0db8e8962aff
``` 

And the test run:

```powershell
PS C:\Users\Administrator\dev\nerdctl> go test --count=1 --test.run=TestListProcessContainer -v ./cmd/...
test target: "nerdctl"
=== RUN   TestListProcessContainer
    container_list_windows_test.go:79: container nerdctl-testlistprocesscontainerlist is now running
--- PASS: TestListProcessContainer (3.24s)
=== RUN   TestListProcessContainerWideMode
    container_list_windows_test.go:79: container nerdctl-testlistprocesscontainerwidemodelistWithMode is now running
--- PASS: TestListProcessContainerWideMode (3.04s)
=== RUN   TestListProcessContainerWithLabels
    container_list_windows_test.go:79: container nerdctl-testlistprocesscontainerwithlabelslistWithLabels is now running
--- PASS: TestListProcessContainerWithLabels (2.98s)
PASS
ok      github.com/containerd/nerdctl/cmd/nerdctl       9.325s
```

Do you know by any chance which version of Windows the cirrus CI is using?

## Comment 3 — 2023-07-31T13:09:57Z — https://github.com/containerd/containerd/issues/8891#issuecomment-1658344366

Does this happen consistently or is it a flake?

## Comment 4 — 2023-07-31T14:26:32Z — https://github.com/containerd/containerd/issues/8891#issuecomment-1658478461

Thanks @gabriel-samfira 

> Do you know by any chance which version of Windows the cirrus CI is using?

"windows-2019-core-for-containers"

https://github.com/cirruslabs/vm-images/blob/06077e85ee45822355246e989cbbd7df1a51bcd8/googlecompute/windows_images.json

> Does this happen consistently or is it a flake?

Consistently.

## Comment 5 — 2023-07-31T16:18:52Z — https://github.com/containerd/containerd/issues/8891#issuecomment-1658713746

Will spin up a ltsc2019 in the morning and will try to reproduce. There is something strange in the way the `unmounter()` and `Mount()` functions are called in nerdctl: https://github.com/containerd/nerdctl/blob/main/pkg/cmd/container/run_mount.go#L181-L184

The `tempDir` should be used in both cases. But it seems the unmounter receives `m.Source` and the `Mount()` function receives a subfolder in `tempDir`. Will test in the morning.
