# Contributing

Thanks for looking. Small, focused pull requests are the easiest to review and merge.

## Setting up

```
git clone https://github.com/omarelshamy25x/shamy-jadwal.git
cd shamy-jadwal
python -m pip install -e .[test]
pytest -q
```

Python 3.8 and up. No runtime dependencies: the standard library is the whole toolkit, and
that is a feature.

## What makes a good change

1. **One thing per pull request.** A mark, a spacing rule, a checker code.
2. **A test that would fail without your change.** Say in the pull request how you checked
   that: remove the change, watch the test fail.
3. **Say which rule the change follows.** Typography rules for Arabic punctuation differ by
   style guide; name the one you are following, or explain why the change is the safer
   default.
4. **Honesty about what you did not run.** If you did not run the full suite, say so.

## Good first issues

Issues labelled `good first issue` are scoped to one file and one test. Comment "I'll take
this" and open a pull request when it works; nothing has to be assigned first.

One account can hold up to three claimed issues at a time: claim more and the first three
stand, while the rest stay open for other people until those are done.

## What will not be merged

- Copied code or copied text from another project, whatever its licence. Write it yourself.
- A new dependency for something the standard library already does.
- A change that starts reordering words or inserting directional control characters. This
  library fixes characters; layout belongs to the renderer.

## After you open a pull request

It gets reviewed the same day. The owner merges working pull requests with a merge commit, so
your commit stays under your name.

Prepared with AI assistance.
