# The install command, tested from GitHub (2026-12-08 04:51 UTC)

README.md gives one install command: `pi install git:github.com/<owner>/<repo>@<frozen tag>`.
Before the tag exists, we ran the same command against `main` (commit `a1a6372`) in a fresh
sandbox container (`copperline-pi-sandbox:1.8.0`, Pi 1.8.0, Node 24), with no keys at all:

```sh
docker run --rm -e COPPERLINE_TRACE_DIR=/tmp/trace -e COPPERLINE_ROUTER=off \
  --entrypoint sh copperline-pi-sandbox:1.8.0 -c '
    pi install git:github.com/Jogoraa/trp2-week1-routed-harness
    pi list
    cd /tmp && pi --print --mode json --no-session --provider anthropic --model copperline-router "say hi"
    cat /tmp/trace/events.jsonl'
```

What happened:

- `pi install` cloned the repository and ran npm, which added 1 package (`yaml`). Pi itself
  and `typebox` are peer dependencies, so the Pi already in the container was used, not a second copy.
  `pi list` shows `git:github.com/Jogoraa/trp2-week1-routed-harness` under user packages.
- `pi --model copperline-router` was accepted: the model exists only because the extension
  registered it. The plugin wrote its first event:
  `{"type":"plugin_loaded","plugin":"copperline-router","plugin_version":"1.0.4","pi_version":"1.8.0","policy_version":"1.4.1","policy_path":"/home/dev/.pi/agent/git/github.com/Jogoraa/trp2-week1-routed-harness/policy/routing-policy.yaml","engine":"rules","routing":"off",…}`
- Pi then stopped with `No API key found for anthropic`, as expected with no key passed. No
  model was called and nothing was billed.

So the package manifest (`package.json`, `pi.extensions`), the policy path, and the
dependencies work when installed from GitHub. To be repeated with the frozen tag on Friday.
