import streamlit as st
import re
import json
import csv
import io
from dataclasses import dataclass, asdict
from typing import List, Tuple, Dict
from enum import Enum
from collections import defaultdict

class TokenType(Enum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    STRING = "STRING"
    OPERATOR = "OPERATOR"
    COMPARISON = "COMPARISON"
    ASSIGNMENT = "ASSIGNMENT"
    DELIMITER = "DELIMITER"
    COMMENT = "COMMENT"
    NEWLINE = "NEWLINE"
    WHITESPACE = "WHITESPACE"
    ERROR = "ERROR"

@dataclass
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int
    
    def to_dict(self):
        return {
            "type": self.type.value,
            "lexeme": self.lexeme,
            "line": self.line,
            "column": self.column
        }

@dataclass
class SymbolEntry:
    name: str
    occurrences: int
    lines: List[int]
    first_seen_line: int
    first_seen_column: int

LANGUAGE_CONFIGS = {
    "General (All Languages)": {
        "keywords": {
            'if', 'else', 'elif', 'while', 'for', 'do', 'break', 'continue',
            'return', 'def', 'class', 'import', 'from', 'as', 'try', 'except',
            'finally', 'raise', 'with', 'lambda', 'yield', 'global', 'nonlocal',
            'assert', 'pass', 'del', 'in', 'not', 'and', 'or', 'is', 'None',
            'True', 'False', 'int', 'float', 'str', 'bool', 'list', 'dict',
            'set', 'tuple', 'print', 'input', 'len', 'range', 'type',
            'void', 'char', 'double', 'long', 'short', 'unsigned', 'signed',
            'const', 'static', 'struct', 'enum', 'switch', 'case', 'default',
            'goto', 'sizeof', 'typedef', 'extern', 'register', 'volatile',
            'var', 'let', 'function', 'async', 'await', 'new', 'this',
            'super', 'extends', 'implements', 'interface', 'public', 'private',
            'protected', 'abstract', 'final', 'synchronized', 'native',
            'package', 'throws', 'throw', 'instanceof', 'null', 'true', 'false'
        },
        "comment_patterns": [r'//[^\n]*', r'#[^\n]*', r'/\*[\s\S]*?\*/'],
        "string_patterns": [r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'"],
    },
    "Python": {
        "keywords": {
            'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await',
            'break', 'class', 'continue', 'def', 'del', 'elif', 'else', 'except',
            'finally', 'for', 'from', 'global', 'if', 'import', 'in', 'is',
            'lambda', 'nonlocal', 'not', 'or', 'pass', 'raise', 'return', 'try',
            'while', 'with', 'yield', 'print', 'input', 'len', 'range', 'type',
            'int', 'float', 'str', 'bool', 'list', 'dict', 'set', 'tuple'
        },
        "comment_patterns": [r'#[^\n]*', r'"""[\s\S]*?"""', r"'''[\s\S]*?'''"],
        "string_patterns": [r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'", r'f"[^"]*"', r"f'[^']*'"],
    },
    "C/C++": {
        "keywords": {
            'auto', 'break', 'case', 'char', 'const', 'continue', 'default', 'do',
            'double', 'else', 'enum', 'extern', 'float', 'for', 'goto', 'if',
            'int', 'long', 'register', 'return', 'short', 'signed', 'sizeof',
            'static', 'struct', 'switch', 'typedef', 'union', 'unsigned', 'void',
            'volatile', 'while', 'class', 'public', 'private', 'protected',
            'virtual', 'template', 'typename', 'namespace', 'using', 'try',
            'catch', 'throw', 'new', 'delete', 'this', 'nullptr', 'true', 'false',
            'bool', 'inline', 'explicit', 'friend', 'operator', 'sizeof',
            'printf', 'scanf', 'cout', 'cin', 'endl', 'include', 'define'
        },
        "comment_patterns": [r'//[^\n]*', r'/\*[\s\S]*?\*/'],
        "string_patterns": [r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'"],
    },
    "JavaScript/TypeScript": {
        "keywords": {
            'abstract', 'arguments', 'await', 'boolean', 'break', 'byte', 'case',
            'catch', 'char', 'class', 'const', 'continue', 'debugger', 'default',
            'delete', 'do', 'double', 'else', 'enum', 'eval', 'export', 'extends',
            'false', 'final', 'finally', 'float', 'for', 'function', 'goto', 'if',
            'implements', 'import', 'in', 'instanceof', 'int', 'interface', 'let',
            'long', 'native', 'new', 'null', 'package', 'private', 'protected',
            'public', 'return', 'short', 'static', 'super', 'switch', 'synchronized',
            'this', 'throw', 'throws', 'transient', 'true', 'try', 'typeof',
            'var', 'void', 'volatile', 'while', 'with', 'yield', 'async',
            'console', 'log', 'undefined', 'NaN', 'Infinity', 'type', 'any',
            'string', 'number', 'object', 'symbol', 'never', 'unknown'
        },
        "comment_patterns": [r'//[^\n]*', r'/\*[\s\S]*?\*/'],
        "string_patterns": [r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'", r'`(?:[^`\\]|\\.)*`'],
    },
    "Java": {
        "keywords": {
            'abstract', 'assert', 'boolean', 'break', 'byte', 'case', 'catch',
            'char', 'class', 'const', 'continue', 'default', 'do', 'double',
            'else', 'enum', 'extends', 'final', 'finally', 'float', 'for', 'goto',
            'if', 'implements', 'import', 'instanceof', 'int', 'interface', 'long',
            'native', 'new', 'package', 'private', 'protected', 'public', 'return',
            'short', 'static', 'strictfp', 'super', 'switch', 'synchronized',
            'this', 'throw', 'throws', 'transient', 'try', 'void', 'volatile',
            'while', 'true', 'false', 'null', 'System', 'out', 'println', 'String'
        },
        "comment_patterns": [r'//[^\n]*', r'/\*[\s\S]*?\*/'],
        "string_patterns": [r'"(?:[^"\\]|\\.)*"', r"'(?:[^'\\]|\\.)*'"],
    }
}

class LexicalAnalyzer:
    def __init__(self, source_code: str, language: str = "General (All Languages)"):
        self.source = source_code
        self.tokens: List[Token] = []
        self.errors: List[Token] = []
        self.position = 0
        self.line = 1
        self.column = 1
        self.language = language
        self.config = LANGUAGE_CONFIGS.get(language, LANGUAGE_CONFIGS["General (All Languages)"])
        self.keywords = self.config["keywords"]
        self.symbol_table: Dict[str, SymbolEntry] = {}
        self._build_patterns()
    
    def _build_patterns(self):
        self.token_patterns = []
        
        for pattern in self.config["comment_patterns"]:
            self.token_patterns.append((pattern, TokenType.COMMENT))
        
        for pattern in self.config["string_patterns"]:
            self.token_patterns.append((pattern, TokenType.STRING))
        
        self.token_patterns.extend([
            (r'\d+\.\d+([eE][+-]?\d+)?', TokenType.FLOAT),
            (r'0x[0-9a-fA-F]+', TokenType.INTEGER),
            (r'0b[01]+', TokenType.INTEGER),
            (r'0o[0-7]+', TokenType.INTEGER),
            (r'\d+([eE][+-]?\d+)?', TokenType.INTEGER),
            (r'[a-zA-Z_][a-zA-Z0-9_]*', TokenType.IDENTIFIER),
            (r'===|!==', TokenType.COMPARISON),
            (r'==|!=|<=|>=|<|>', TokenType.COMPARISON),
            (r'=>', TokenType.OPERATOR),
            (r'\+\+|--|&&|\|\||<<|>>|>>>', TokenType.OPERATOR),
            (r'\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<=|>>=', TokenType.ASSIGNMENT),
            (r'\*\*', TokenType.OPERATOR),
            (r'[+\-*/%&|^~!]', TokenType.OPERATOR),
            (r'=', TokenType.ASSIGNMENT),
            (r'->', TokenType.OPERATOR),
            (r'::', TokenType.OPERATOR),
            (r'[(){}\[\];,:.?@#$\\]', TokenType.DELIMITER),
            (r'\n', TokenType.NEWLINE),
            (r'[ \t]+', TokenType.WHITESPACE),
        ])
    
    def analyze(self) -> Tuple[List[Token], List[Token]]:
        while self.position < len(self.source):
            match_found = False
            
            for pattern, token_type in self.token_patterns:
                regex = re.compile(pattern)
                match = regex.match(self.source, self.position)
                
                if match:
                    lexeme = match.group(0)
                    
                    if token_type == TokenType.IDENTIFIER and lexeme in self.keywords:
                        token_type = TokenType.KEYWORD
                    
                    if token_type not in (TokenType.WHITESPACE,):
                        token = Token(token_type, lexeme, self.line, self.column)
                        self.tokens.append(token)
                        
                        if token_type == TokenType.IDENTIFIER:
                            self._update_symbol_table(lexeme, self.line, self.column)
                    
                    for char in lexeme:
                        if char == '\n':
                            self.line += 1
                            self.column = 1
                        else:
                            self.column += 1
                    
                    self.position = match.end()
                    match_found = True
                    break
            
            if not match_found:
                error_char = self.source[self.position]
                error_token = Token(TokenType.ERROR, error_char, self.line, self.column)
                self.errors.append(error_token)
                self.tokens.append(error_token)
                self.position += 1
                self.column += 1
        
        return self.tokens, self.errors
    
    def _update_symbol_table(self, name: str, line: int, column: int):
        if name in self.symbol_table:
            self.symbol_table[name].occurrences += 1
            if line not in self.symbol_table[name].lines:
                self.symbol_table[name].lines.append(line)
        else:
            self.symbol_table[name] = SymbolEntry(
                name=name,
                occurrences=1,
                lines=[line],
                first_seen_line=line,
                first_seen_column=column
            )
    
    def get_symbol_table(self) -> Dict[str, SymbolEntry]:
        return self.symbol_table

def get_token_color(token_type: TokenType) -> str:
    colors = {
        TokenType.KEYWORD: "#FF6B6B",
        TokenType.IDENTIFIER: "#4ECDC4",
        TokenType.INTEGER: "#45B7D1",
        TokenType.FLOAT: "#45B7D1",
        TokenType.STRING: "#98D8C8",
        TokenType.OPERATOR: "#F7DC6F",
        TokenType.COMPARISON: "#F7DC6F",
        TokenType.ASSIGNMENT: "#BB8FCE",
        TokenType.DELIMITER: "#85C1E9",
        TokenType.COMMENT: "#95A5A6",
        TokenType.NEWLINE: "#BDC3C7",
        TokenType.ERROR: "#E74C3C",
    }
    return colors.get(token_type, "#FFFFFF")

def generate_csv_report(tokens: List[Token]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["#", "Token Type", "Lexeme", "Line", "Column"])
    for i, token in enumerate(tokens, 1):
        if token.type != TokenType.NEWLINE:
            writer.writerow([i, token.type.value, token.lexeme, token.line, token.column])
    return output.getvalue()

def generate_json_report(tokens: List[Token], symbol_table: Dict[str, SymbolEntry]) -> str:
    visible_tokens = [t for t in tokens if t.type != TokenType.NEWLINE]
    report = {
        "summary": {
            "total_tokens": len(visible_tokens),
            "token_types": {}
        },
        "tokens": [t.to_dict() for t in visible_tokens],
        "symbol_table": {
            name: {
                "occurrences": entry.occurrences,
                "lines": entry.lines,
                "first_seen": {"line": entry.first_seen_line, "column": entry.first_seen_column}
            }
            for name, entry in symbol_table.items()
        }
    }
    
    for token in visible_tokens:
        type_name = token.type.value
        report["summary"]["token_types"][type_name] = report["summary"]["token_types"].get(type_name, 0) + 1
    
    return json.dumps(report, indent=2)

EXAMPLE_CODES = {
    "Python-style": '''def factorial(n):
    if n <= 1:
        return 1
    else:
        return n * factorial(n - 1)

result = factorial(5)
print("Factorial:", result)
''',
    "C-style": '''int main() {
    int x = 10;
    float y = 3.14;
    
    if (x > 5) {
        printf("Hello World");
    }
    
    for (int i = 0; i < x; i++) {
        y += 1.5;
    }
    
    return 0;
}
''',
    "JavaScript-style": '''function greet(name) {
    let message = "Hello, " + name;
    console.log(message);
    return message;
}

const numbers = [1, 2, 3, 4, 5];
let sum = 0;

for (let i = 0; i < numbers.length; i++) {
    sum += numbers[i];
}
''',
    "Mixed Example": '''# Calculate area
def calculate_area(width, height):
    area = width * height
    if area > 100:
        return "Large"
    elif area >= 50:
        return "Medium"
    else:
        return "Small"

x = 15.5
y = 20
result = calculate_area(x, y)
'''
}

st.set_page_config(
    page_title="Lexical Analyzer",
    page_icon="🔍",
    layout="wide"
)

if 'last_example' not in st.session_state:
    st.session_state.last_example = "Custom"

st.title("🔍 Lexical Analyzer")
st.markdown("*Tokenize and analyze source code for programming languages*")

st.markdown("---")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Source Code Input")
    
    lang_col, example_col = st.columns(2)
    
    with lang_col:
        selected_language = st.selectbox(
            "Language syntax:",
            list(LANGUAGE_CONFIGS.keys())
        )
    
    with example_col:
        example_choice = st.selectbox(
            "Load example code:",
            ["Custom"] + list(EXAMPLE_CODES.keys()),
            key="example_selector"
        )
    
    if example_choice != st.session_state.last_example:
        st.session_state.last_example = example_choice
        if example_choice != "Custom":
            st.session_state.code_input = EXAMPLE_CODES[example_choice]
        st.rerun()
    
    if 'code_input' not in st.session_state:
        st.session_state.code_input = ""
    
    source_code = st.text_area(
        "Enter your source code:",
        height=350,
        key="code_input",
        placeholder="Enter your code here..."
    )
    
    analyze_button = st.button("🔍 Analyze Code", type="primary", use_container_width=True)

with col2:
    st.subheader("📊 Analysis Results")
    
    if analyze_button and source_code.strip():
        analyzer = LexicalAnalyzer(source_code, selected_language)
        tokens, errors = analyzer.analyze()
        symbol_table = analyzer.get_symbol_table()
        
        visible_tokens = [t for t in tokens if t.type != TokenType.NEWLINE]
        
        st.markdown(f"**Total Tokens:** {len(visible_tokens)} | **Identifiers:** {len(symbol_table)} | **Errors:** {len(errors)}")
        
        if errors:
            st.error(f"⚠️ Found {len(errors)} invalid token(s)")
            for err in errors:
                st.warning(f"Line {err.line}, Column {err.column}: Invalid character '{err.lexeme}'")
        
        st.markdown("---")
        
        download_col1, download_col2 = st.columns(2)
        with download_col1:
            csv_report = generate_csv_report(tokens)
            st.download_button(
                label="📄 Download CSV Report",
                data=csv_report,
                file_name="lexical_analysis.csv",
                mime="text/csv",
                use_container_width=True
            )
        with download_col2:
            json_report = generate_json_report(tokens, symbol_table)
            st.download_button(
                label="📋 Download JSON Report",
                data=json_report,
                file_name="lexical_analysis.json",
                mime="application/json",
                use_container_width=True
            )
        
        st.markdown("---")
        
        result_tab1, result_tab2, result_tab3 = st.tabs(["Token Table", "Symbol Table", "Statistics"])
        
        with result_tab1:
            table_data = []
            for i, token in enumerate(visible_tokens, 1):
                table_data.append({
                    "#": i,
                    "Token Type": token.type.value,
                    "Lexeme": token.lexeme if len(token.lexeme) <= 30 else token.lexeme[:27] + "...",
                    "Line": token.line,
                    "Column": token.column
                })
            
            if table_data:
                st.dataframe(
                    table_data,
                    use_container_width=True,
                    hide_index=True,
                    height=300
                )
        
        with result_tab2:
            st.markdown("### Identifier Symbol Table")
            if symbol_table:
                symbol_data = []
                for name, entry in sorted(symbol_table.items()):
                    symbol_data.append({
                        "Identifier": name,
                        "Occurrences": entry.occurrences,
                        "First Seen": f"Line {entry.first_seen_line}, Col {entry.first_seen_column}",
                        "Lines": ", ".join(map(str, entry.lines[:10])) + ("..." if len(entry.lines) > 10 else "")
                    })
                
                st.dataframe(
                    symbol_data,
                    use_container_width=True,
                    hide_index=True,
                    height=300
                )
            else:
                st.info("No identifiers found in the source code.")
        
        with result_tab3:
            token_counts = {}
            for token in visible_tokens:
                type_name = token.type.value
                token_counts[type_name] = token_counts.get(type_name, 0) + 1
            
            stat_cols = st.columns(4)
            for idx, (token_type, count) in enumerate(sorted(token_counts.items())):
                with stat_cols[idx % 4]:
                    color = get_token_color(TokenType[token_type])
                    st.markdown(
                        f'<div style="background-color: {color}20; padding: 10px; '
                        f'border-left: 4px solid {color}; border-radius: 4px; margin: 5px 0;">'
                        f'<strong>{token_type}</strong><br>{count}</div>',
                        unsafe_allow_html=True
                    )
    
    elif analyze_button:
        st.warning("Please enter some source code to analyze.")
    else:
        st.info("👈 Enter source code on the left and click 'Analyze Code' to see the tokens.")

st.markdown("---")

with st.expander("ℹ️ About Token Types"):
    st.markdown("""
    | Token Type | Description | Examples |
    |------------|-------------|----------|
    | **KEYWORD** | Reserved language words | `if`, `else`, `while`, `for`, `def`, `return` |
    | **IDENTIFIER** | Variable/function names | `myVar`, `calculate`, `result` |
    | **INTEGER** | Whole numbers | `42`, `100`, `0x1F`, `0b1010` |
    | **FLOAT** | Decimal numbers | `3.14`, `2.5`, `1.0e10` |
    | **STRING** | Text in quotes | `"hello"`, `'world'` |
    | **OPERATOR** | Arithmetic/logical operators | `+`, `-`, `*`, `/`, `&&`, `\|\|` |
    | **COMPARISON** | Comparison operators | `==`, `!=`, `<`, `>`, `<=`, `>=` |
    | **ASSIGNMENT** | Assignment operators | `=`, `+=`, `-=`, `*=` |
    | **DELIMITER** | Punctuation/brackets | `(`, `)`, `{`, `}`, `;`, `,` |
    | **COMMENT** | Code comments | `// comment`, `# comment` |
    | **ERROR** | Invalid characters | Unrecognized symbols |
    """)

with st.expander("🔧 Supported Language Patterns"):
    st.markdown(f"""
    **Currently selected:** {selected_language if 'selected_language' in dir() else 'General (All Languages)'}
    
    | Language | Keywords | Comments | Strings |
    |----------|----------|----------|---------|
    | **General** | All common keywords | `//`, `#`, `/* */` | `"..."`, `'...'` |
    | **Python** | Python-specific | `#`, `'''`, `\"\"\"` | `"..."`, `'...'`, f-strings |
    | **C/C++** | C/C++ keywords | `//`, `/* */` | `"..."`, `'...'` |
    | **JavaScript/TypeScript** | JS/TS keywords | `//`, `/* */` | `"..."`, `'...'`, `` `...` `` |
    | **Java** | Java keywords | `//`, `/* */` | `"..."`, `'...'` |
    """)

st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888;'>"
    "Lexical Analyzer for Simple Programming Language"
    "</div>",
    unsafe_allow_html=True
)
