#!/usr/bin/env python3
"""
KOMPY v1.0 – A beginner-friendly, English-like programming language interpreter.

Usage: python kompy.py source.kompy

Features:
  - Case-insensitive syntax
  - Auto-correcting typos (Leamon Rule / Forgiveness Engine)
  - Console Mode (default) and DOM Mode (triggered by import)
  - Variables, math, control flow, strings, lists, file I/O, error handling
  - Multi-word variable names in verbal assignments
"""

# =============================================================================
# KOMPY v1.0 – A beginner-friendly, English-like programming language
# Maintainer: Animesh Bora (age 15, from Assam, India)
# Online name: kaku_dev
#
# Learn my DOM language "Klick" at: https://kakudev-web.github.io/Learn-klick
# My games & apps: https://kakudev-web.github.io/Alzaro
# Learn chess: https://kakudev-web.github.io/ChessMIX
#
# You can sponsor me or support these projects via the websites above!
# =============================================================================

import sys
import os
import re

# =============================================================================
# LEAMON RULE – Forgiveness Engine
# =============================================================================

TYPO_MAP = {
    "colr": "color",
    "colour": "color",
    "clor": "color",
    "bakground": "background",
    "backgrond": "background",
    "backround": "background",
    "bckground": "background",
    "centr": "centre",
    "center": "centre",
    "cente": "centre",
    "centar": "centre",
    "titl": "titled",
    "titel": "titled",
    "titeld": "titled",
    "btns": "button",
    "buton": "button",
    "buttn": "button",
    "botton": "button",
    "buttom": "button",
    "shwo": "show",
    "shw": "show",
    "sho": "show",
    "displya": "display",
    "disply": "display",
    "repat": "repeat",
    "repaet": "repeat",
    "repet": "repeat",
    "whle": "while",
    "wile": "while",
    "stor": "store",
    "sotre": "store",
    "stroe": "store",
    "lenght": "length",
    "lenth": "length",
    "lengt": "length",
    "postion": "position",
    "positon": "position",
    "posistion": "position",
    "charactr": "character",
    "charachter": "character",
    "converrt": "convert",
    "uppercse": "uppercase",
    "lowercse": "lowercase",
    "gretaer": "greater",
    "graeter": "greater",
    "greator": "greater",
    "lss": "less",
    "les": "less",
    "equl": "equal",
    "equel": "equal",
    "multipli": "multiply",
    "mutliply": "multiply",
    "multipy": "multiply",
    "divde": "divide",
    "devide": "divide",
    "subtarct": "subtract",
    "subract": "subtract",
    "subt": "subtract",
    "modul": "modulo",
    "modullo": "modulo",
    "imprt": "import",
    "imort": "import",
    "finsh": "finish",
    "finsih": "finish",
    "piant": "paint",
    "pait": "paint",
    "paintt": "paint",
    "mke": "make",
    "mak": "make",
    "wirte": "write",
    "writ": "write",
    "wrte": "write",
    "raed": "read",
    "reed": "read",
    "appnd": "append",
    "apend": "append",
    "tmes": "times",
    "timse": "times",
    "thn": "then",
    "thne": "then",
    "lst": "list",
    "listt": "list",
    "nmber": "number",
    "numbr": "number",
    "treu": "true",
    "ture": "true",
    "flase": "false",
    "fasle": "false",
    "nul": "null",
    "nll": "null",
    "fil": "file",
    "fiel": "file",
    "jion": "join",
    "jon": "join",
    "ad": "add",
    "addd": "add",
    "pring": "print",
    "pirnt": "print",
    "strng": "string",
    "strign": "string",
    "numer": "number",
    "posiiton": "position",
    "charcater": "character",
}

# These words are ONLY reserved as command keywords at the START of a line.
# They are NOT reserved as variable names.
COMMAND_KEYWORDS = {
    'show', 'add', 'subtract', 'multiply', 'divide', 'modulo',
    'if', 'then', 'repeat', 'while', 'import',
    'make', 'paint', 'finish',
    'join', 'get', 'convert',
    'read', 'write', 'try', 'catch',
}

# Words that have syntactic meaning inside expressions/statements
# but CAN be used as variable names when context is clear
SYNTAX_WORDS = {
    'text', 'and', 'or', 'not', 'store', 'in', 'is',
    'greater', 'than', 'less', 'equal', 'to', 'times',
    'page', 'titled', 'at', 'centre', 'button',
    'background', 'with', 'color', 'from', 'by',
    'length', 'of', 'character', 'position',
    'uppercase', 'lowercase', 'list', 'named',
    'file', 'true', 'false', 'null', 'the',
}


def apply_typo_correction(word):
    # FIX: Removed the check that blocked correction to command keywords.
    # Commands are context-sensitive (only at line start), so typos like
    # "shwo" should always correct to "show". The dispatcher handles context.
    """Apply Leamon Rule typo correction to a single word."""
    lower = word.lower()
    if lower in TYPO_MAP:
        return TYPO_MAP[lower]
    return lower


def normalize_line(line):
    """
    Normalize a line: collapse whitespace, apply typo corrections.
    Preserves string literals (double-quoted) exactly as-is.
    """
    parts = []
    current = 0
    in_string = False
    i = 0

    while i < len(line):
        if line[i] == '"' and (i == 0 or line[i - 1] != '\\'):
            if not in_string:
                parts.append(('code', line[current:i]))
                current = i
                in_string = True
            else:
                parts.append(('string', line[current:i + 1]))
                current = i + 1
                in_string = False
            i += 1
        else:
            i += 1

    if current < len(line):
        if in_string:
            parts.append(('string', line[current:]))
        else:
            parts.append(('code', line[current:]))

    result = []
    for ptype, ptext in parts:
        if ptype == 'string':
            result.append(ptext)
        else:
            ptext = re.sub(r'\s+', ' ', ptext)
            words = ptext.split(' ')
            corrected = []
            for w in words:
                if w:
                    corrected.append(apply_typo_correction(w))
                else:
                    corrected.append(w)
            result.append(' '.join(corrected))

    return ''.join(result)


# =============================================================================
# EXPRESSION EVALUATOR
# =============================================================================

class ExpressionEvaluator:
    """
    Evaluates mathematical/string expressions with proper PEMDAS ordering.
    Supports: +, -, *, /, %, parentheses, variables (including multi-word),
    string concatenation, list access via <list> at position <index>.
    """

    def __init__(self, variables, lists):
        self.variables = variables
        self.lists = lists

    def evaluate(self, expr_str):
        """Evaluate an expression string and return the result."""
        expr_str = expr_str.strip()
        if not expr_str:
            return None

        # FIX: Pre-substitute known multi-word variables BEFORE tokenizing.
        # This ensures "my name" is recognized as a single unit in expressions.
        expr_str = self._substitute_multiword_vars(expr_str)

        tokens = self._tokenize_expr(expr_str)
        if not tokens:
            return None

        pos = [0]
        result = self._parse_or(tokens, pos)
        return result

    def _substitute_multiword_vars(self, expr_str):
        # FIX: Replace known multi-word variable names with placeholder tokens
        # before tokenization, so they don't get split apart.
        # Sort by length descending to match longest names first.
        multiword_vars = [(name, val) for name, val in self.variables.items() if ' ' in name]
        multiword_vars.sort(key=lambda x: len(x[0]), reverse=True)

        result = expr_str
        for var_name, var_val in multiword_vars:
            # Use word boundaries to avoid partial matches inside strings
            # We need to be careful not to replace inside quoted strings
            pattern = re.compile(r'(?<!["\w])' + re.escape(var_name) + r'(?!["\w])', re.IGNORECASE)
            
            # Build replacement: we'll use a unique placeholder
            placeholder = f"__MWVAR_{hash(var_name) & 0xFFFFFFFF}__"
            
            # Store the mapping for later resolution
            if not hasattr(self, '_mw_placeholders'):
                self._mw_placeholders = {}
            self._mw_placeholders[placeholder.lower()] = var_val
            
            # Only replace if not inside a string literal
            new_result = []
            i = 0
            in_string = False
            last_end = 0
            
            while i < len(result):
                if result[i] == '"' and (i == 0 or result[i-1] != '\\'):
                    in_string = not in_string
                    i += 1
                elif not in_string:
                    match = pattern.match(result, i)
                    if match:
                        new_result.append(result[last_end:i])
                        new_result.append(placeholder)
                        i = match.end()
                        last_end = i
                    else:
                        i += 1
                else:
                    i += 1
            new_result.append(result[last_end:])
            result = ''.join(new_result)
        
        return result

    def _tokenize_expr(self, expr_str):
        """Tokenize an expression string for the evaluator."""
        tokens = []
        i = 0

        while i < len(expr_str):
            ch = expr_str[i]

            if ch in ' \t':
                i += 1
                continue

            if ch == '"':
                j = i + 1
                while j < len(expr_str) and expr_str[j] != '"':
                    if expr_str[j] == '\\':
                        j += 1
                    j += 1
                if j < len(expr_str):
                    j += 1
                s = expr_str[i + 1:j - 1]
                s = s.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')
                tokens.append(('STRING', s))
                i = j
                continue

            if ch.isdigit() or (ch == '.' and i + 1 < len(expr_str) and expr_str[i + 1].isdigit()):
                j = i
                has_dot = False
                while j < len(expr_str) and (expr_str[j].isdigit() or (expr_str[j] == '.' and not has_dot)):
                    if expr_str[j] == '.':
                        has_dot = True
                    j += 1
                num_str = expr_str[i:j]
                if has_dot:
                    tokens.append(('NUMBER', float(num_str)))
                else:
                    tokens.append(('NUMBER', int(num_str)))
                i = j
                continue

            if ch in '+-*/%':
                tokens.append(('OP', ch))
                i += 1
                continue

            if ch in '()':
                tokens.append(('PAREN', ch))
                i += 1
                continue

            if ch.isalpha() or ch == '_':
                j = i
                while j < len(expr_str) and (expr_str[j].isalpha() or expr_str[j].isdigit() or expr_str[j] in '_'):
                    j += 1
                word = expr_str[i:j]
                lower = word.lower()

                if lower == 'true':
                    tokens.append(('BOOL', True))
                elif lower == 'false':
                    tokens.append(('BOOL', False))
                elif lower == 'null':
                    tokens.append(('NULL', None))
                elif lower in ('and', 'or', 'not'):
                    tokens.append(('LOGIC', lower))
                elif lower == 'at':
                    tokens.append(('AT', 'at'))
                elif lower == 'position':
                    tokens.append(('POSITION', 'position'))
                elif lower in ('greater', 'less', 'equal'):
                    tokens.append(('CMP_WORD', lower))
                elif lower == 'than':
                    tokens.append(('CMP_WORD', 'than'))
                elif lower == 'to':
                    tokens.append(('CMP_WORD', 'to'))
                else:
                    tokens.append(('VAR', word))
                i = j
                continue

            if ch in '<>=!':
                if i + 1 < len(expr_str) and expr_str[i + 1] == '=':
                    tokens.append(('CMP', expr_str[i:i + 2]))
                    i += 2
                else:
                    tokens.append(('CMP', ch))
                    i += 1
                continue

            i += 1

        return tokens

    def _resolve_value(self, token):
        """Resolve a token to its actual value."""
        ttype, tval = token

        if ttype == 'NUMBER':
            return tval
        elif ttype == 'STRING':
            return tval
        elif ttype == 'BOOL':
            return tval
        elif ttype == 'NULL':
            return None
        elif ttype == 'VAR':
            var_name = tval.lower()
            # FIX: Check for multi-word variable placeholders first
            if hasattr(self, '_mw_placeholders') and var_name in self._mw_placeholders:
                return self._mw_placeholders[var_name]
            if var_name in self.variables:
                return self.variables[var_name]
            if var_name in self.lists:
                return self.lists[var_name]
            if tval in self.variables:
                return self.variables[tval]
            if tval in self.lists:
                return self.lists[tval]
            # Undefined variables default to 0
            return 0
        return tval

    def _try_resolve_multiword_var(self, tokens, pos):
        """
        Try to resolve consecutive VAR tokens as a multi-word variable name.
        Tries longest match first (greedy), falling back to shorter matches.
        Returns (value, token_count) or (None, 0) if no match.
        """
        if pos[0] >= len(tokens):
            return None, 0

        start_pos = pos[0]
        var_parts = []
        max_lookahead = 0

        # Collect all consecutive VAR tokens
        temp_pos = start_pos
        while temp_pos < len(tokens) and tokens[temp_pos][0] == 'VAR':
            var_parts.append(tokens[temp_pos][1])
            temp_pos += 1
            max_lookahead += 1

        if max_lookahead <= 1:
            return None, 0

        # Try longest match first, then shorter
        for length in range(max_lookahead, 1, -1):
            multi_name = ' '.join(var_parts[:length]).lower()
            if multi_name in self.variables:
                pos[0] = start_pos + length
                return self.variables[multi_name], length
            if multi_name in self.lists:
                pos[0] = start_pos + length
                return self.lists[multi_name], length

        return None, 0

    def _parse_or(self, tokens, pos):
        """Parse logical OR (lowest precedence)."""
        left = self._parse_and(tokens, pos)
        while pos[0] < len(tokens) and tokens[pos[0]] == ('LOGIC', 'or'):
            pos[0] += 1
            right = self._parse_and(tokens, pos)
            left = bool(left) or bool(right)
        return left

    def _parse_and(self, tokens, pos):
        """Parse logical AND."""
        left = self._parse_not(tokens, pos)
        while pos[0] < len(tokens) and tokens[pos[0]] == ('LOGIC', 'and'):
            pos[0] += 1
            right = self._parse_not(tokens, pos)
            left = bool(left) and bool(right)
        return left

    def _parse_not(self, tokens, pos):
        """Parse logical NOT."""
        if pos[0] < len(tokens) and tokens[pos[0]] == ('LOGIC', 'not'):
            pos[0] += 1
            val = self._parse_not(tokens, pos)
            return not bool(val)
        return self._parse_comparison(tokens, pos)

    def _parse_comparison(self, tokens, pos):
        """Parse comparison operators."""
        left = self._parse_addition(tokens, pos)

        while pos[0] < len(tokens):
            if tokens[pos[0]][0] == 'CMP':
                op = tokens[pos[0]][1]
                pos[0] += 1
                right = self._parse_addition(tokens, pos)
                if op == '==':
                    left = left == right
                elif op == '!=':
                    left = left != right
                elif op == '<':
                    left = left < right
                elif op == '>':
                    left = left > right
                elif op == '<=':
                    left = left <= right
                elif op == '>=':
                    left = left >= right
            elif tokens[pos[0]][0] == 'CMP_WORD':
                word = tokens[pos[0]][1]
                if word == 'greater':
                    pos[0] += 1
                    if pos[0] < len(tokens) and tokens[pos[0]] == ('CMP_WORD', 'than'):
                        pos[0] += 1
                        if (pos[0] + 2 < len(tokens) and
                            tokens[pos[0]] == ('LOGIC', 'or') and
                            tokens[pos[0] + 1] == ('CMP_WORD', 'equal') and
                            tokens[pos[0] + 2] == ('CMP_WORD', 'to')):
                            pos[0] += 3
                            right = self._parse_addition(tokens, pos)
                            left = left >= right
                        else:
                            right = self._parse_addition(tokens, pos)
                            left = left > right
                    else:
                        break
                elif word == 'less':
                    pos[0] += 1
                    if pos[0] < len(tokens) and tokens[pos[0]] == ('CMP_WORD', 'than'):
                        pos[0] += 1
                        if (pos[0] + 2 < len(tokens) and
                            tokens[pos[0]] == ('LOGIC', 'or') and
                            tokens[pos[0] + 1] == ('CMP_WORD', 'equal') and
                            tokens[pos[0] + 2] == ('CMP_WORD', 'to')):
                            pos[0] += 3
                            right = self._parse_addition(tokens, pos)
                            left = left <= right
                        else:
                            right = self._parse_addition(tokens, pos)
                            left = left < right
                    else:
                        break
                elif word == 'equal':
                    pos[0] += 1
                    if pos[0] < len(tokens) and tokens[pos[0]] == ('CMP_WORD', 'to'):
                        pos[0] += 1
                        right = self._parse_addition(tokens, pos)
                        left = left == right
                    else:
                        break
                else:
                    break
            else:
                break
        return left

    def _parse_addition(self, tokens, pos):
        """Parse addition and subtraction."""
        left = self._parse_multiplication(tokens, pos)
        while pos[0] < len(tokens) and tokens[pos[0]][0] == 'OP' and tokens[pos[0]][1] in '+-':
            op = tokens[pos[0]][1]
            pos[0] += 1
            right = self._parse_multiplication(tokens, pos)
            if op == '+':
                if isinstance(left, str) or isinstance(right, str):
                    left = self._value_to_string(left) + self._value_to_string(right)
                else:
                    left = left + right
            elif op == '-':
                left = left - right
        return left

    def _parse_multiplication(self, tokens, pos):
        """Parse multiplication, division, modulo."""
        left = self._parse_unary(tokens, pos)
        while pos[0] < len(tokens) and tokens[pos[0]][0] == 'OP' and tokens[pos[0]][1] in '*/%':
            op = tokens[pos[0]][1]
            pos[0] += 1
            right = self._parse_unary(tokens, pos)
            if op == '*':
                left = left * right
            elif op == '/':
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left / right
                if isinstance(left, float) and left == int(left):
                    left = int(left)
            elif op == '%':
                if right == 0:
                    raise ZeroDivisionError("Modulo by zero")
                left = left % right
        return left

    def _parse_unary(self, tokens, pos):
        """Parse unary + and -."""
        if pos[0] < len(tokens) and tokens[pos[0]][0] == 'OP' and tokens[pos[0]][1] == '-':
            pos[0] += 1
            val = self._parse_primary(tokens, pos)
            return -val
        if pos[0] < len(tokens) and tokens[pos[0]][0] == 'OP' and tokens[pos[0]][1] == '+':
            pos[0] += 1
            return self._parse_primary(tokens, pos)
        return self._parse_primary(tokens, pos)

    def _parse_primary(self, tokens, pos):
        """Parse primary values: numbers, strings, variables, parenthesized
        expressions, list access, multi-word variable names."""
        if pos[0] >= len(tokens):
            return 0

        token = tokens[pos[0]]

        # Parenthesized expression
        if token[0] == 'PAREN' and token[1] == '(':
            pos[0] += 1
            val = self._parse_or(tokens, pos)
            if pos[0] < len(tokens) and tokens[pos[0]][0] == 'PAREN' and tokens[pos[0]][1] == ')':
                pos[0] += 1
            return val

        # Variable (possibly multi-word or with list access)
        if token[0] == 'VAR':
            # First try multi-word variable name
            saved_pos = pos[0]
            multi_val, count = self._try_resolve_multiword_var(tokens, pos)

            if count > 0:
                # Successfully resolved multi-word variable
                # Check for list access on the result
                if (pos[0] < len(tokens) and
                    tokens[pos[0]] == ('AT', 'at') and
                    pos[0] + 1 < len(tokens) and
                    tokens[pos[0] + 1] == ('POSITION', 'position')):
                    pos[0] += 2
                    index = self._parse_primary(tokens, pos)
                    index = int(index)
                    if isinstance(multi_val, (list, str)):
                        if 0 <= index < len(multi_val):
                            return multi_val[index]
                        else:
                            raise IndexError(f"Index {index} out of range")
                    return 0
                return multi_val

            # No multi-word match found, reset position
            pos[0] = saved_pos
            var_name = token[1].lower()

            # Check for single-word list access: <var> at position <expr>
            if (pos[0] + 2 < len(tokens) and
                tokens[pos[0] + 1] == ('AT', 'at') and
                tokens[pos[0] + 2] == ('POSITION', 'position')):
                pos[0] += 3  # Skip var, 'at', 'position'
                index = self._parse_primary(tokens, pos)
                index = int(index)

                if var_name in self.lists:
                    lst = self.lists[var_name]
                    if 0 <= index < len(lst):
                        return lst[index]
                    else:
                        raise IndexError(f"Index {index} out of range for list '{var_name}'")
                elif var_name in self.variables:
                    val = self.variables[var_name]
                    if isinstance(val, (list, str)):
                        if 0 <= index < len(val):
                            return val[index]
                        else:
                            raise IndexError(f"Index {index} out of range")
                    else:
                        raise TypeError(f"'{var_name}' is not indexable")
                else:
                    return 0

            # Simple single-word variable
            pos[0] += 1
            return self._resolve_value(token)

        # All other token types
        pos[0] += 1
        return self._resolve_value(token)

    def _value_to_string(self, val):
        """Convert a value to string for display."""
        if val is None:
            return "null"
        if isinstance(val, bool):
            return "true" if val else "false"
        if isinstance(val, float) and val == int(val):
            return str(int(val))
        if isinstance(val, list):
            items = [repr(item) if isinstance(item, str) else self._value_to_string(item) for item in val]
            return '[' + ', '.join(items) + ']'
        return str(val)


# =============================================================================
# INTERPRETER
# =============================================================================

class KompyInterpreter:
    """Main interpreter for KOMPY v1.0."""

    def __init__(self):
        self.variables = {}
        self.lists = {}
        self.mode = 'CONSOLE'
        self.dom_commands = []
        self.imported_url = None
        self.page_title = "KOMPY Page"
        self.lines = []
        self.current_line = 0
        self.in_multiline_comment = False
        self.evaluator = ExpressionEvaluator(self.variables, self.lists)
        self.try_lines = []
        self.catch_lines = []
        self.collecting_try = False
        self.collecting_catch = False
        self.base_indent = 0

    def run_file(self, filepath):
        """Load and execute a .kompy file."""
        if not os.path.exists(filepath):
            print(f"[KOMPY Error] File not found: {filepath}")
            return

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                source = f.read()
        except Exception as e:
            print(f"[KOMPY Error] Could not read file: {e}")
            return

        self.lines = source.split('\n')
        self.current_line = 0

        while self.current_line < len(self.lines):
            self._execute_line(self.current_line)
            self.current_line += 1

        if self.mode == 'DOM':
            self._generate_html()

    def _get_indent_level(self, line):
        """Get the number of leading spaces in a line."""
        count = 0
        for ch in line:
            if ch == ' ':
                count += 1
            elif ch == '\t':
                count += 4
            else:
                break
        return count

    def _is_indented(self, line):
        """Check if a line has any indentation."""
        return len(line) > 0 and line[0] in ' \t'

    def _execute_line(self, line_idx):
        """Execute a single line by index."""
        if line_idx >= len(self.lines):
            return

        raw_line = self.lines[line_idx]
        line_num = line_idx + 1

        # Handle multi-line comments
        if self.in_multiline_comment:
            if '*/' in raw_line:
                self.in_multiline_comment = False
                after = raw_line[raw_line.index('*/') + 2:]
                if after.strip():
                    self.lines[line_idx] = after
                    self._execute_line(line_idx)
            return

        if '/*' in raw_line:
            before = raw_line[:raw_line.index('/*')]
            after_comment = raw_line[raw_line.index('/*') + 2:]
            if '*/' in after_comment:
                rest = after_comment[after_comment.index('*/') + 2:]
                combined = before + rest
                if combined.strip():
                    self.lines[line_idx] = combined
                    self._execute_line(line_idx)
                return
            else:
                self.in_multiline_comment = True
                if before.strip():
                    self.lines[line_idx] = before
                    self._execute_line(line_idx)
                return

        line_no_comment = self._strip_comment(raw_line)
        is_indented = self._is_indented(raw_line)

        # Try/catch block collection
        if self.collecting_try or self.collecting_catch:
            stripped = line_no_comment.strip().lower()
            if stripped.startswith('catch') and self.collecting_try and not is_indented:
                self.collecting_try = False
                self.collecting_catch = True
                return
            elif is_indented and self.collecting_try:
                self.try_lines.append(line_no_comment)
                return
            elif is_indented and self.collecting_catch:
                self.catch_lines.append(line_no_comment)
                return
            elif self.collecting_catch and not is_indented and stripped:
                self.collecting_catch = False
                self._execute_try_catch()
            elif self.collecting_try and not is_indented and stripped:
                self.collecting_try = False
                self._execute_try_catch()

        stripped = line_no_comment.strip()
        if not stripped:
            return

        normalized = normalize_line(stripped)

        try:
            self._dispatch(normalized, line_num, self._get_indent_level(raw_line))
        except Exception as e:
            print(f"[KOMPY Warning] Line {line_num}: {e}")

    def _strip_comment(self, line):
        """Remove single-line comments (//) while respecting string literals."""
        in_string = False
        i = 0
        while i < len(line):
            if line[i] == '"' and (i == 0 or line[i - 1] != '\\'):
                in_string = not in_string
            elif not in_string and i + 1 < len(line) and line[i:i + 2] == '//':
                return line[:i]
            i += 1
        return line

    def _dispatch(self, line, line_num, indent=0):
        """Route a normalized line to the appropriate handler."""
        lower = line.lower().strip()

        if not lower:
            return

        # DOM mode
        if self.mode == 'DOM':
            if lower.startswith('finish page') or lower == 'finish page':
                self._generate_html()
                self.mode = 'CONSOLE'
                return
            dom_keywords = ['make page', 'add text', 'add button', 'paint', 'set']
            is_dom_cmd = any(lower.startswith(kw) for kw in dom_keywords)
            if is_dom_cmd:
                self.dom_commands.append(line)
                return

        # Try/Catch
        if lower.rstrip(':').strip() == 'try':
            self.collecting_try = True
            self.try_lines = []
            self.catch_lines = []
            return

        if lower.rstrip(':').strip() == 'catch':
            self.collecting_catch = True
            return

        # Import
        if lower.startswith('import'):
            self._handle_import(line, line_num)
            return

        # Show
        if lower.startswith('show ') or lower == 'show':
            self._handle_show(line, line_num)
            return

        # Add text
        if re.match(r'^add\s+text\s+', lower):
            self._handle_add_text(line, line_num)
            return

        # String operations
        if lower.startswith('join '):
            self._handle_join(line, line_num)
            return

        if lower.startswith('get length of '):
            self._handle_get_length(line, line_num)
            return

        if lower.startswith('get character '):
            self._handle_get_character(line, line_num)
            return

        if lower.startswith('convert '):
            self._handle_convert(line, line_num)
            return

        # List creation
        if re.match(r'^make\s+list\s+named\s+', lower):
            self._handle_make_list(line, line_num)
            return

        # Add to list
        add_to_list_match = re.match(r'^add\s+(.+?)\s+to\s+(\S+)\s*$', lower)
        if add_to_list_match:
            list_name = add_to_list_match.group(2).lower()
            if list_name in self.lists:
                self._handle_add_to_list(line, line_num)
                return

        # Verbal math
        if lower.startswith('add ') and 'store in' in lower:
            self._handle_verbal_math(line, line_num)
            return
        if lower.startswith('subtract ') and 'store in' in lower:
            self._handle_verbal_math(line, line_num)
            return
        if lower.startswith('multiply ') and 'store in' in lower:
            self._handle_verbal_math(line, line_num)
            return
        if lower.startswith('divide ') and 'store in' in lower:
            self._handle_verbal_math(line, line_num)
            return
        if lower.startswith('modulo ') and 'store in' in lower:
            self._handle_verbal_math(line, line_num)
            return

        # Add to variable (add 1 to x)
        if add_to_list_match:
            val_str = add_to_list_match.group(1)
            var_name = add_to_list_match.group(2).lower()
            if var_name in self.variables:
                val = self._resolve_expr(val_str)
                self.variables[var_name] = self.variables[var_name] + val
                return
            val = self._resolve_expr(val_str)
            self.variables[var_name] = val
            return

        # Control flow
        if lower.startswith('if '):
            self._handle_if(line, line_num)
            return

        if lower.startswith('repeat '):
            self._handle_repeat(line, line_num)
            return

        if lower.startswith('while '):
            self._handle_while(line, line_num)
            return

        # File I/O
        if lower.startswith('read file'):
            self._handle_read_file(line, line_num)
            return

        if lower.startswith('write file'):
            self._handle_write_file(line, line_num)
            return

        # Symbolic assignment (x = expr)
        if '=' in line and not lower.startswith('if '):
            eq_pos = line.index('=')
            if eq_pos > 0 and line[eq_pos - 1] not in '!<>':
                if eq_pos + 1 < len(line) and line[eq_pos + 1] != '=':
                    self._handle_assignment_symbolic(line, line_num)
                    return
                elif eq_pos + 1 >= len(line):
                    self._handle_assignment_symbolic(line, line_num)
                    return

        # Verbal assignment (name is value) — supports multi-word names
        if ' is ' in lower:
            self._handle_assignment_is(line, line_num)
            return

        if lower.startswith('finish'):
            return

        print(f"[KOMPY Warning] Line {line_num}: Unrecognized command: {line}")

    # =========================================================================
    # HANDLERS
    # =========================================================================

    def _resolve_expr(self, expr_str):
        """Evaluate an expression string using the expression evaluator."""
        expr_str = expr_str.strip()

        # FIX: Improved string literal detection - only treat as literal if
        # the FIRST closing quote is at the END of the expression.
        # This prevents "Hello, " + var + "!" from being treated as one string.
        if expr_str.startswith('"'):
            # Find the matching closing quote (handling escapes)
            i = 1
            while i < len(expr_str):
                if expr_str[i] == '\\' and i + 1 < len(expr_str):
                    i += 2  # Skip escaped character
                elif expr_str[i] == '"':
                    break
                else:
                    i += 1
            # Only treat as simple string if closing quote is at the very end
            if i == len(expr_str) - 1:
                s = expr_str[1:-1]
                s = s.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')
                return s
            # Otherwise fall through to evaluator for complex expression

        lwr = expr_str.lower()
        if lwr == 'true':
            return True
        if lwr == 'false':
            return False
        if lwr == 'null':
            return None

        # Number
        try:
            if '.' in expr_str:
                return float(expr_str)
            return int(expr_str)
        except ValueError:
            pass

        # Simple single-word variable
        if re.match(r'^[a-zA-Z_][a-zA-Z0-9_-]*$', expr_str):
            var_name = expr_str.lower()
            if var_name in self.variables:
                return self.variables[var_name]
            if var_name in self.lists:
                return self.lists[var_name]
            return 0

        # Multi-word variable (no operators, just words separated by spaces)
        if re.match(r'^[a-zA-Z_][a-zA-Z0-9_ ]*$', expr_str) and '+' not in expr_str and '*' not in expr_str and '/' not in expr_str and '%' not in expr_str:
            var_name = expr_str.lower().strip()
            if var_name in self.variables:
                return self.variables[var_name]
            if var_name in self.lists:
                return self.lists[var_name]

        # Complex expression – use evaluator
        return self.evaluator.evaluate(expr_str)

    def _value_to_string(self, val):
        """Convert a value to string for display."""
        if val is None:
            return "null"
        if isinstance(val, bool):
            return "true" if val else "false"
        if isinstance(val, float) and val == int(val):
            return str(int(val))
        if isinstance(val, list):
            items = [repr(item) if isinstance(item, str) else self._value_to_string(item) for item in val]
            return '[' + ', '.join(items) + ']'
        return str(val)

    def _validate_variable_name(self, var_name, line_num, allow_spaces=False):
        """Validate that a variable name is valid."""
        if not allow_spaces and ' ' in var_name:
            raise ValueError(f"Invalid variable name: '{var_name}' (spaces not allowed)")

        # Only reject if the ENTIRE name is a command keyword
        # (single-word names that are commands like 'show', 'if', etc.)
        stripped = var_name.strip().lower()
        if stripped in COMMAND_KEYWORDS:
            raise ValueError(f"Invalid variable name: '{var_name}' (reserved command keyword)")

        if not allow_spaces and not re.match(r'^[a-zA-Z_][a-zA-Z0-9_-]*$', var_name):
            raise ValueError(f"Invalid variable name: '{var_name}'")

        if allow_spaces and not re.match(r'^[a-zA-Z_][a-zA-Z0-9_ -]*$', var_name):
            raise ValueError(f"Invalid variable name: '{var_name}'")

        return True

    def _handle_show(self, line, line_num):
        """Handle: show <expression>"""
        content = re.sub(r'^show\s+', '', line, flags=re.IGNORECASE).strip()

        if not content:
            print()
            return

        # List access: show <list> at position <n>
        at_pos_match = re.match(r'^(\S+)\s+at\s+position\s+(.+)$', content, re.IGNORECASE)
        if at_pos_match:
            list_name = at_pos_match.group(1).lower()
            idx_expr = at_pos_match.group(2)
            if list_name in self.lists:
                idx = int(self._resolve_expr(idx_expr))
                lst = self.lists[list_name]
                if 0 <= idx < len(lst):
                    print(self._value_to_string(lst[idx]))
                else:
                    raise IndexError(f"Index {idx} out of range for list '{list_name}'")
                return
            elif list_name in self.variables:
                val = self.variables[list_name]
                if isinstance(val, (list, str)):
                    idx = int(self._resolve_expr(idx_expr))
                    if 0 <= idx < len(val):
                        print(self._value_to_string(val[idx]))
                    else:
                        raise IndexError(f"Index {idx} out of range")
                    return

        # Bare list name
        if content.lower() in self.lists:
            print(self._value_to_string(self.lists[content.lower()]))
            return

        # Bare variable name (single word, no operators)
        if re.match(r'^[a-zA-Z_][a-zA-Z0-9_-]*$', content):
            var_name = content.lower()
            if var_name in self.variables:
                print(self._value_to_string(self.variables[var_name]))
                return
            if var_name in self.lists:
                print(self._value_to_string(self.lists[var_name]))
                return

        # Multi-word bare variable name (no operators like +)
        if '+' not in content and '*' not in content and '/' not in content and '%' not in content:
            potential_var = content.lower().strip()
            if potential_var in self.variables:
                print(self._value_to_string(self.variables[potential_var]))
                return
            if potential_var in self.lists:
                print(self._value_to_string(self.lists[potential_var]))
                return

        # Expression evaluation
        val = self._resolve_expr(content)
        print(self._value_to_string(val))

    def _handle_add_text(self, line, line_num):
        """Handle: add text <expression>"""
        content = re.sub(r'^add\s+text\s+', '', line, flags=re.IGNORECASE).strip()

        if not content:
            print()
            return

        val = self._resolve_expr(content)
        print(self._value_to_string(val))

    def _handle_import(self, line, line_num):
        """Handle: import "URL" """
        match = re.search(r'"([^"]*)"', line)
        if match:
            self.imported_url = match.group(1)
            self.mode = 'DOM'
            self.dom_commands = []
            print(f"[KOMPY] Switched to DOM mode. Imported: {self.imported_url}")
        else:
            print(f"[KOMPY Warning] Line {line_num}: import requires a URL in double quotes")

    def _handle_assignment_symbolic(self, line, line_num):
        """Handle: variable = expression (NO spaces allowed in name)"""
        eq_idx = line.index('=')
        var_name = line[:eq_idx].strip()
        var_name_lower = var_name.lower()
        expr_str = line[eq_idx + 1:].strip()

        self._validate_variable_name(var_name_lower, line_num, allow_spaces=False)

        value = self._resolve_expr(expr_str)
        self.variables[var_name_lower] = value

    def _handle_assignment_is(self, line, line_num):
        """Handle: variable is value (multi-word names ALLOWED)"""
        match = re.match(r'^(.+?)\s+is\s+(.*)', line, re.IGNORECASE)
        if match:
            var_name = match.group(1).strip()
            var_name_lower = var_name.lower()
            expr_str = match.group(2).strip()

            self._validate_variable_name(var_name_lower, line_num, allow_spaces=True)

            value = self._resolve_expr(expr_str)
            self.variables[var_name_lower] = value
        else:
            print(f"[KOMPY Warning] Line {line_num}: Could not parse 'is' assignment")

    def _handle_verbal_math(self, line, line_num):
        """Handle verbal math: add/subtract/multiply/divide/modulo ... store in ..."""
        lower = line.lower()

        store_match = re.search(r'store\s+in\s+(\S+)', lower)
        if not store_match:
            raise SyntaxError("Missing 'store in <variable>'")

        result_var = store_match.group(1)
        self._validate_variable_name(result_var, line_num)

        before_store = line[:store_match.start()].strip()
        before_store_lower = before_store.lower()

        result = None

        # add X and Y
        m = re.match(r'^add\s+(.+?)\s+and\s+(.+)$', before_store_lower)
        if m:
            a = self._resolve_expr(m.group(1))
            b = self._resolve_expr(m.group(2))
            if isinstance(a, str) or isinstance(b, str):
                result = str(a) + str(b)
            else:
                result = a + b

        # subtract X from Y
        if result is None:
            m = re.match(r'^subtract\s+(.+?)\s+from\s+(.+)$', before_store_lower)
            if m:
                a = self._resolve_expr(m.group(1))
                b = self._resolve_expr(m.group(2))
                result = b - a

        # multiply X by Y
        if result is None:
            m = re.match(r'^multiply\s+(.+?)\s+by\s+(.+)$', before_store_lower)
            if m:
                a = self._resolve_expr(m.group(1))
                b = self._resolve_expr(m.group(2))
                result = a * b

        # divide X by Y
        if result is None:
            m = re.match(r'^divide\s+(.+?)\s+by\s+(.+)$', before_store_lower)
            if m:
                a = self._resolve_expr(m.group(1))
                b = self._resolve_expr(m.group(2))
                if b == 0:
                    raise ZeroDivisionError("Division by zero")
                result = a / b
                if isinstance(result, float) and result == int(result):
                    result = int(result)

        # modulo X and Y
        if result is None:
            m = re.match(r'^modulo\s+(.+?)\s+and\s+(.+)$', before_store_lower)
            if m:
                a = self._resolve_expr(m.group(1))
                b = self._resolve_expr(m.group(2))
                if b == 0:
                    raise ZeroDivisionError("Modulo by zero")
                result = a % b

        if result is not None:
            self.variables[result_var] = result
        else:
            raise SyntaxError("Could not parse verbal math expression")

    def _handle_if(self, line, line_num):
        """Handle: if <condition> then <action>"""
        content = re.sub(r'^if\s+', '', line, flags=re.IGNORECASE).strip()

        then_parts = re.split(r'\s+then\s+', content, maxsplit=1, flags=re.IGNORECASE)

        if len(then_parts) == 2:
            condition_str = then_parts[0].strip()
            action_str = then_parts[1].strip()
        else:
            condition_str = content
            action_str = None

        condition_result = self._evaluate_condition(condition_str)

        if condition_result and action_str:
            self._dispatch(normalize_line(action_str), line_num)

    def _evaluate_condition(self, condition_str):
        """Evaluate a verbal or symbolic condition."""
        lower = condition_str.lower().strip()

        comparisons = [
            (r'^(.+?)\s+greater\s+than\s+or\s+equal\s+to\s+(.+)$', '>='),
            (r'^(.+?)\s+less\s+than\s+or\s+equal\s+to\s+(.+)$', '<='),
            (r'^(.+?)\s+not\s+equal\s+to\s+(.+)$', '!='),
            (r'^(.+?)\s+greater\s+than\s+(.+)$', '>'),
            (r'^(.+?)\s+less\s+than\s+(.+)$', '<'),
            (r'^(.+?)\s+equal\s+to\s+(.+)$', '=='),
        ]

        for pattern, op in comparisons:
            m = re.match(pattern, lower)
            if m:
                left = self._resolve_expr(m.group(1).strip())
                right = self._resolve_expr(m.group(2).strip())

                if op == '>':
                    return left > right
                elif op == '<':
                    return left < right
                elif op == '>=':
                    return left >= right
                elif op == '<=':
                    return left <= right
                elif op == '==':
                    return left == right
                elif op == '!=':
                    return left != right

        symbolic_comparisons = [
            (r'^(.+?)\s*>=\s*(.+)$', '>='),
            (r'^(.+?)\s*<=\s*(.+)$', '<='),
            (r'^(.+?)\s*!=\s*(.+)$', '!='),
            (r'^(.+?)\s*==\s*(.+)$', '=='),
            (r'^(.+?)\s*>\s*(.+)$', '>'),
            (r'^(.+?)\s*<\s*(.+)$', '<'),
        ]

        for pattern, op in symbolic_comparisons:
            m = re.match(pattern, condition_str)
            if m:
                left = self._resolve_expr(m.group(1).strip())
                right = self._resolve_expr(m.group(2).strip())

                if op == '>':
                    return left > right
                elif op == '<':
                    return left < right
                elif op == '>=':
                    return left >= right
                elif op == '<=':
                    return left <= right
                elif op == '==':
                    return left == right
                elif op == '!=':
                    return left != right

        and_parts = re.split(r'\s+and\s+', lower)
        if len(and_parts) > 1:
            return all(self._evaluate_condition(part) for part in and_parts)

        or_parts = re.split(r'\s+or\s+', lower)
        if len(or_parts) > 1:
            return any(self._evaluate_condition(part) for part in or_parts)

        if lower.startswith('not '):
            return not self._evaluate_condition(lower[4:])

        val = self._resolve_expr(condition_str)
        return bool(val)

    def _handle_repeat(self, line, line_num):
        """Handle: repeat N times:"""
        match = re.match(r'^repeat\s+(.+?)\s+times\s*:?\s*$', line, re.IGNORECASE)
        if not match:
            print(f"[KOMPY Warning] Line {line_num}: Could not parse repeat statement")
            return

        count_expr = match.group(1)
        count = int(self._resolve_expr(count_expr))

        block_lines = self._collect_block(self.current_line)

        for i in range(count):
            self.variables['i'] = i
            for bl in block_lines:
                try:
                    normalized = normalize_line(bl.strip())
                    self._dispatch(normalized, line_num)
                except Exception as e:
                    print(f"[KOMPY Warning] Line {line_num}: {e}")

    def _handle_while(self, line, line_num):
        """Handle: while <condition>:"""
        match = re.match(r'^while\s+(.+?)\s*:\s*$', line, re.IGNORECASE)
        if not match:
            print(f"[KOMPY Warning] Line {line_num}: Could not parse while statement")
            return

        condition_str = match.group(1)
        block_lines = self._collect_block(self.current_line)

        max_iterations = 100000
        iterations = 0

        while self._evaluate_condition(condition_str) and iterations < max_iterations:
            for bl in block_lines:
                try:
                    normalized = normalize_line(bl.strip())
                    self._dispatch(normalized, line_num)
                except Exception as e:
                    print(f"[KOMPY Warning] Line {line_num}: {e}")
            iterations += 1

        if iterations >= max_iterations:
            print(f"[KOMPY Warning] Line {line_num}: While loop exceeded maximum iterations ({max_iterations})")

    def _collect_block(self, header_line_idx):
        """Collect indented lines after a block header."""
        block_lines = []
        idx = header_line_idx + 1
        header_indent = self._get_indent_level(self.lines[header_line_idx])

        while idx < len(self.lines):
            raw = self.lines[idx]
            line_indent = self._get_indent_level(raw)
            stripped = raw.strip()

            if not stripped:
                next_idx = idx + 1
                while next_idx < len(self.lines) and not self.lines[next_idx].strip():
                    next_idx += 1
                if next_idx < len(self.lines):
                    next_indent = self._get_indent_level(self.lines[next_idx])
                    if next_indent > header_indent:
                        block_lines.append(raw)
                        idx += 1
                        continue
                break

            if line_indent > header_indent:
                block_lines.append(raw)
                idx += 1
            else:
                break

        self.current_line = idx - 1
        return block_lines

    def _handle_join(self, line, line_num):
        """Handle: join <str1> and <str2> store in <var>"""
        match = re.match(r'^join\s+(.+?)\s+and\s+(.+?)\s+store\s+in\s+(\S+)$', line, re.IGNORECASE)
        if match:
            a = self._resolve_expr(match.group(1).strip())
            b = self._resolve_expr(match.group(2).strip())
            var_name = match.group(3).strip().lower()
            self._validate_variable_name(var_name, line_num)
            self.variables[var_name] = str(a) + str(b)
        else:
            raise SyntaxError("Could not parse join statement")

    def _handle_get_length(self, line, line_num):
        """Handle: get length of <var_or_literal> store in <var>"""
        match = re.match(r'^get\s+length\s+of\s+(.+?)\s+store\s+in\s+(\S+)$', line, re.IGNORECASE)
        if match:
            source_expr = match.group(1).strip()
            target = match.group(2).strip().lower()
            self._validate_variable_name(target, line_num)

            if source_expr.startswith('"') and source_expr.endswith('"'):
                val = source_expr[1:-1]
                val = val.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')
                self.variables[target] = len(val)
            else:
                source = source_expr.lower()
                if source in self.variables:
                    val = self.variables[source]
                    if isinstance(val, str):
                        self.variables[target] = len(val)
                    else:
                        self.variables[target] = len(str(val))
                elif source in self.lists:
                    self.variables[target] = len(self.lists[source])
                else:
                    self.variables[target] = 1
        else:
            raise SyntaxError("Could not parse 'get length of' statement")

    def _handle_get_character(self, line, line_num):
        """Handle: get character at position <n> of <var_or_literal> store in <var>"""
        match = re.match(
            r'^get\s+character\s+at\s+position\s+(.+?)\s+of\s+(.+?)\s+store\s+in\s+(\S+)$',
            line, re.IGNORECASE
        )
        if match:
            idx = int(self._resolve_expr(match.group(1).strip()))
            source_expr = match.group(2).strip()
            target = match.group(3).strip().lower()
            self._validate_variable_name(target, line_num)

            if source_expr.startswith('"') and source_expr.endswith('"'):
                val = source_expr[1:-1]
                val = val.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')
            else:
                source = source_expr.lower()
                if source in self.variables:
                    val = str(self.variables[source])
                else:
                    val = "0"

            if 0 <= idx < len(val):
                self.variables[target] = val[idx]
            else:
                raise IndexError(f"Index {idx} out of range for string of length {len(val)}")
        else:
            raise SyntaxError("Could not parse 'get character' statement")

    def _handle_convert(self, line, line_num):
        """Handle: convert <var_or_literal> to uppercase/lowercase store in <var>"""
        match = re.match(
            r'^convert\s+(.+?)\s+to\s+(uppercase|lowercase)\s+store\s+in\s+(\S+)$',
            line, re.IGNORECASE
        )
        if match:
            source_expr = match.group(1).strip()
            direction = match.group(2).strip().lower()
            target = match.group(3).strip().lower()
            self._validate_variable_name(target, line_num)

            if source_expr.startswith('"') and source_expr.endswith('"'):
                val = source_expr[1:-1]
                val = val.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\\\\', '\\')
            else:
                source = source_expr.lower()
                if source in self.variables:
                    val = str(self.variables[source])
                else:
                    val = "0"

            if direction == 'uppercase':
                self.variables[target] = val.upper()
            else:
                self.variables[target] = val.lower()
        else:
            raise SyntaxError("Could not parse 'convert' statement")

    def _handle_make_list(self, line, line_num):
        """Handle: make list named <name>"""
        match = re.match(r'^make\s+list\s+named\s+(\S+)$', line, re.IGNORECASE)
        if match:
            list_name = match.group(1).strip().lower()
            self._validate_variable_name(list_name, line_num)
            self.lists[list_name] = []
        else:
            raise SyntaxError("Could not parse 'make list' statement")

    def _handle_add_to_list(self, line, line_num):
        """Handle: add <value> to <list>"""
        match = re.match(r'^add\s+(.+?)\s+to\s+(\S+)$', line, re.IGNORECASE)
        if match:
            val_expr = match.group(1).strip()
            list_name = match.group(2).strip().lower()
            val = self._resolve_expr(val_expr)
            if list_name in self.lists:
                self.lists[list_name].append(val)
            else:
                raise NameError(f"List '{list_name}' not found")
        else:
            raise SyntaxError("Could not parse 'add to list' statement")

    def _handle_read_file(self, line, line_num):
        """Handle: read file "filename" store in <var>"""
        match = re.match(r'^read\s+file\s+"([^"]+)"\s+store\s+in\s+(\S+)$', line, re.IGNORECASE)
        if match:
            filename = match.group(1)
            var_name = match.group(2).strip().lower()
            self._validate_variable_name(var_name, line_num)
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.variables[var_name] = f.read()
            except FileNotFoundError:
                raise FileNotFoundError(f"File not found: {filename}")
            except Exception as e:
                raise IOError(f"Error reading file: {e}")
        else:
            raise SyntaxError("Could not parse 'read file' statement")

    def _handle_write_file(self, line, line_num):
        """Handle: write file "filename" with <content>"""
        match = re.match(r'^write\s+file\s+"([^"]+)"\s+with\s+(.*)', line, re.IGNORECASE)
        if match:
            filename = match.group(1)
            content_expr = match.group(2).strip()
            content = self._resolve_expr(content_expr)
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self._value_to_string(content))
            except Exception as e:
                raise IOError(f"Error writing file: {e}")
        else:
            raise SyntaxError("Could not parse 'write file' statement")

    def _execute_try_catch(self):
        """Execute collected try/catch blocks."""
        try:
            for tl in self.try_lines:
                normalized = normalize_line(tl.strip())
                self._dispatch(normalized, 0)
        except Exception:
            for cl in self.catch_lines:
                try:
                    normalized = normalize_line(cl.strip())
                    self._dispatch(normalized, 0)
                except Exception as catch_e:
                    print(f"[KOMPY Warning] Error in catch block: {catch_e}")

        self.try_lines = []
        self.catch_lines = []

    def _generate_html(self):
        """Generate output.html from buffered DOM commands."""
        title = self.page_title
        for cmd in self.dom_commands:
            m = re.match(r'^make\s+page\s+titled\s+"([^"]*)"', cmd, re.IGNORECASE)
            if m:
                title = m.group(1)
                break

        script_url = self.imported_url or ""

        js_lines = []
        for cmd in self.dom_commands:
            js_lines.append(f"    {cmd};")

        js_block = "\n".join(js_lines)

        html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>{title}</title>
  <style>
    body {{
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      margin: 0;
      padding: 20px;
      transition: all 0.3s ease;
    }}
    .centered {{
      text-align: center;
    }}
    button {{
      padding: 10px 20px;
      margin: 5px;
      border: none;
      border-radius: 5px;
      cursor: pointer;
      font-size: 16px;
      transition: transform 0.2s, box-shadow 0.2s;
    }}
    button:hover {{
      transform: translateY(-2px);
      box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }}
  </style>
</head>
<body>
  <script src="{script_url}"></script>
  <script>
    // KOMPY DOM Helper Functions
    function addText(text, position) {{
      const p = document.createElement('p');
      p.textContent = text;
      if (position === 'centre' || position === 'center') {{
        p.className = 'centered';
      }}
      document.body.appendChild(p);
    }}

    function addButton(label, onClick) {{
      const btn = document.createElement('button');
      btn.textContent = label;
      if (onClick) btn.onclick = onClick;
      document.body.appendChild(btn);
    }}

    function paintBackground(color) {{
      document.body.style.backgroundColor = color;
    }}

    function paintText(color) {{
      document.body.style.color = color;
    }}

    // KOMPY Generated Commands
{js_block}
  </script>
</body>
</html>"""

        output_path = "output.html"
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"[KOMPY] Generated {output_path}")
        except Exception as e:
            print(f"[KOMPY Error] Could not write {output_path}: {e}")

        self.dom_commands = []
        self.imported_url = None


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    """Main entry point for the KOMPY interpreter."""
    if len(sys.argv) < 2:
        print("KOMPY v1.0 - A beginner-friendly programming language")
        print("Usage: python kompy.py <source.kompy>")
        print()
        print("Options:")
        print("  --verbose    Show startup banner and execution info")
        print()
        print("Example: python kompy.py demo.kompy")
        sys.exit(1)

    source_file = sys.argv[1]
    verbose = '--verbose' in sys.argv

    if verbose:
        print("=" * 50)
        print("  KOMPY v1.0 Interpreter")
        print("  Created by Animesh Bora (kaku_dev)")
        print("=" * 50)
        print()
        print(f"[KOMPY] Running: {source_file}")
        print("-" * 50)

    if not source_file.endswith('.kompy'):
        print(f"[KOMPY Warning] File '{source_file}' does not have .kompy extension, but proceeding anyway.")

    interpreter = KompyInterpreter()

    try:
        interpreter.run_file(source_file)
    except KeyboardInterrupt:
        print("\n[KOMPY] Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"[KOMPY Fatal Error] {e}")
        sys.exit(1)

    if verbose:
        print("-" * 50)
        print("[KOMPY] Execution complete!")


if __name__ == '__main__':
    main()

