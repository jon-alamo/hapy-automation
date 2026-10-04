"""Home Assistant reads a custom integration's UI text from
translations/<lang>.json — strings.json alone is ignored at runtime. Found for
real: with no translations/ folder, the Configure menu rendered its three
options with no readable text. Guards that every form field and menu option the
flows use has a label, in every shipped language."""
import json
import os

from custom_components.hapy_automation import config_flow as cf

ROOT = os.path.join(os.path.dirname(__file__), '..')
LANGS = ('en', 'es')


def _load(name):
    with open(os.path.join(ROOT, name), encoding='utf-8') as f:
        return json.load(f)


def _fields(schema):
    return {str(k) for k in schema.schema}


def _leaf_keys(d, prefix=()):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from _leaf_keys(v, prefix + (k,))
        else:
            yield prefix + (k,)


def test_translation_files_are_valid_and_cover_the_same_keys_as_strings_json():
    strings = set(_leaf_keys(_load('strings.json')))
    for lang in LANGS:
        assert set(_leaf_keys(_load(f'translations/{lang}.json'))) == strings


def test_every_form_field_has_a_label_in_every_language():
    expected = {
        ('config', 'user'): cf._base_schema({}),
        ('config', 'agent'): cf._agent_schema({}),
        ('options', 'repo'): cf._base_schema({}),
        ('options', 'agent'): cf._agent_schema({}),
        ('options', 'host_shell'): cf._host_shell_schema({}),
    }
    for lang in LANGS:
        t = _load(f'translations/{lang}.json')
        for (section, step), schema in expected.items():
            labels = t[section]['step'][step]['data']
            missing = _fields(schema) - set(labels)
            assert not missing, f'{lang}: {section}.{step} missing labels for {missing}'


def test_every_options_menu_entry_has_a_label_in_every_language():
    menu = ['repo', 'agent', 'host_shell']
    for lang in LANGS:
        labels = _load(f'translations/{lang}.json')['options']['step']['init']['menu_options']
        assert set(menu) <= set(labels)


def test_key_display_steps_render_the_public_key_with_real_newlines():
    for lang in LANGS:
        steps = _load(f'translations/{lang}.json')['options']['step']
        for step in ('repo_generate_key', 'host_shell_generate_key'):
            desc = steps[step]['description']
            assert '{public_key}' in desc
            assert '\\n' not in desc  # a literal backslash-n would show up on screen
