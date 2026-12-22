from __future__ import annotations

import math
import re
from typing import Any

import yaml

BREAKS = "\\0\\r\\n\\x85\\u2028\\u2029"
BLANKS = f" \\t{BREAKS}"
BLOCK_WORD = f"(?:[^:{BLANKS}]|:(?![{BLANKS}]))+"
FLOW_WORD = f"(?:[^:,?\\[\\]{{}}{BLANKS}]|:(?![,\\[\\]{{}}{BLANKS}]))+"
BLOCK_WORDS = re.compile(f"(?!#){BLOCK_WORD}(?: +(?!#){BLOCK_WORD})*")
FLOW_WORDS = re.compile(f"(?!#){FLOW_WORD}(?: +(?!#){FLOW_WORD})*")
SINGLE_QUOTED_WORDS = re.compile(f"(?:[^'{BLANKS}]|[ \\t]+(?=[^{BLANKS}]))+")
DOUBLE_QUOTED_WORDS = re.compile(f'(?:[^"\\\\{BLANKS}]|[ \\t]+(?=[^{BLANKS}]))+')
SPACES = re.compile(" +")


class UniqueKeySafeLoader(yaml.SafeLoader):
    def __init__(self, stream: Any):
        super().__init__(stream)
        self.update(math.inf)
        self._next_token_known = False

    def _take(self, words: re.Pattern[str]) -> str:
        found = words.match(self.buffer, self.pointer)
        if found is None:
            return ""
        text = found.group()
        self.pointer += len(text)
        self.index += len(text)
        self.column += len(text) - text.count("\uFEFF")
        return text

    def _know_next_token(self) -> None:
        while self.need_more_tokens():
            self.fetch_more_tokens()
        self._next_token_known = True

    def need_more_tokens(self) -> bool | None:
        if self.tokens and not self.possible_simple_keys:
            return False
        return super().need_more_tokens()

    def check_token(self, *choices: type) -> bool:
        if not self._next_token_known:
            self._know_next_token()
        return bool(self.tokens) and (not choices or isinstance(self.tokens[0], choices))

    def peek_token(self) -> Any:
        if not self._next_token_known:
            self._know_next_token()
        return self.tokens[0] if self.tokens else None

    def get_token(self) -> Any:
        if not self._next_token_known:
            self._know_next_token()
        self._next_token_known = False
        if not self.tokens:
            return None
        self.tokens_taken += 1
        return self.tokens.pop(0)

    def scan_to_next_token(self) -> None:
        self._take(SPACES)
        super().scan_to_next_token()

    def scan_flow_scalar_non_spaces(self, double: bool, start_mark: Any) -> list[str]:
        words = self._take(DOUBLE_QUOTED_WORDS if double else SINGLE_QUOTED_WORDS)
        return [words, *super().scan_flow_scalar_non_spaces(double, start_mark)]

    def scan_plain(self) -> Any:
        words = FLOW_WORDS if self.flow_level else BLOCK_WORDS
        chunks: list[str] = []
        spaces: list[str] = []
        start_mark = end_mark = self.get_mark()
        indent = self.indent + 1
        while text := self._take(words):
            self.allow_simple_key = False
            chunks.extend(spaces)
            chunks.append(text)
            end_mark = self.get_mark()
            spaces = self.scan_plain_spaces(indent, start_mark)
            if not spaces or (not self.flow_level and self.column < indent):
                break
        return yaml.ScalarToken("".join(chunks), True, start_mark, end_mark)


def _unique_mapping(loader: UniqueKeySafeLoader, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping", node.start_mark, f"found duplicate key: {key}", key_node.start_mark)
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeySafeLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)
