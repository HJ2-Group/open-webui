import importlib.util
from pathlib import Path

import pytest
from fastapi import HTTPException

_HELPER = Path(__file__).parents[1] / 'backend' / 'open_webui' / 'utils' / 'chat_input.py'
_SPEC = importlib.util.spec_from_file_location('chat_input_under_test', _HELPER)
_MODULE = importlib.util.module_from_spec(_SPEC)
assert _SPEC and _SPEC.loader
_SPEC.loader.exec_module(_MODULE)
normalize_chat_messages = _MODULE.normalize_chat_messages
apply_model_background_task_policy = _MODULE.apply_model_background_task_policy


def test_missing_history_normalizes_to_empty():
    assert normalize_chat_messages({}) == []


def test_null_history_normalizes_to_empty():
    assert normalize_chat_messages({'messages': None}) == []


def test_empty_history_remains_empty():
    assert normalize_chat_messages({'messages': []}) == []


def test_existing_conversation_history_is_preserved_without_mutation():
    history = [
        {'role': 'system', 'content': 'use local-only model'},
        {'role': 'user', 'content': 'prior question'},
        {'role': 'assistant', 'content': 'prior answer'},
    ]
    assert normalize_chat_messages({'messages': history}) is history
    assert [message['content'] for message in history] == [
        'use local-only model', 'prior question', 'prior answer'
    ]


def test_separate_first_user_message_is_not_appended_to_history():
    history = []
    user_message = {'id': 'user-turn-1', 'role': 'user', 'content': 'Investigate PO 123'}
    payload = {'messages': history, 'user_message': user_message}
    assert normalize_chat_messages(payload) == []
    assert payload['user_message'] is user_message
    assert payload['messages'] == []


def test_model_can_suppress_irrelevant_follow_up_generation_only():
    tasks = {'title_generation': True, 'follow_up_generation': True}
    result = apply_model_background_task_policy(tasks, {'disable_follow_up_generation': True})
    assert result == {'title_generation': True}


def test_follow_up_generation_remains_enabled_for_other_models():
    tasks = {'follow_up_generation': True}
    result = apply_model_background_task_policy(tasks, {})
    assert result == {'follow_up_generation': True}


@pytest.mark.parametrize('value', ['not-an-array', {}, 1, [None], ['bad-message']])
def test_malformed_history_fails_with_client_error(value):
    with pytest.raises(HTTPException) as exc:
        normalize_chat_messages({'messages': value})
    assert exc.value.status_code == 400
