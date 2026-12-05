# Chat request first-turn compatibility

The browser may submit a first turn with `user_message` while `messages` is
omitted, `null`, or an empty array. The chat route normalizes only the history
field to an empty array. It keeps `user_message` separate so the normal chat
creation path stores the user turn once and the completion middleware reloads
the persisted conversation before model dispatch. Existing message arrays are
preserved; malformed non-array history is rejected with HTTP 400.

Model records may set `params.disable_follow_up_generation: true` to suppress
automatically generated follow-up suggestions for a model whose suggestions
are not relevant. This policy does not suppress title generation or change
other models. The flag is opt-in and must be qualified in staging before it is
set on the Corporate Brain production model.

Targeted deterministic regression tests:

```sh
python -m pytest -q tests/test_chat_input.py
```

This helper-level suite does not replace the isolated Open WebUI API and real
browser checks. Release acceptance must verify that a first-turn user message
and existing conversation history reach the selected model once, and that the
answer renders through the normal browser/WebSocket path.
