import streamlit as st
import re
from dataclasses import dataclass
from typing import List, Tuple
from enum import Enum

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

class LexicalAnalyzer:
    KEYWORDS = {
        'if', 'else', 'elif', 'while', 'for', 'do', 'break', 'continue',
        'return', 'def', 'class', 'import', 'from', 'as', 'try', 'except',
        'finally', 'raise', 'with', 'lambda', 'yield', 'global', 'nonlocal',
        'assert', 'pass', 'del', 'in', 'not', 'and', 'or', 'is', 'None',
        'True', 'False', 'int', 'float', 'str', 'bool', 'list', 'dict',
        'set', 'tuple', 'print', 'input', 'len', 'range', 'type',
        'void', 'char', 'double', 'long', 'short', 'unsigned', 'signed',
        'const', 'static', 'struct', 'enum', 'switch', 'case', 'default',
        'goto', 'sizeof', 'typedef', 'extern', 'register', 'volatile',
        'var', 'let', 'const', 'function', 'async', 'await', 'new', 'this',
        'super', 'extends', 'implements', 'interface', 'public', 'private',
        'protected', 'abstract', 'final', 'synchronized', 'native',
        'package', 'throws', 'throw', 'instanceof', 'null', 'true', 'false'
    }
    
    TOKEN_PATTERNS = [
        (r'//[^\n]*', TokenType.COMMENT),
        (r'#[^\n]*', TokenType.COMMENT),
        (r'/\*[\s\S]*?\*/', TokenType.COMMENT),
        (r'"(?:[^"\\]|\\.)*"', TokenType.STRING),
        (r"'(?:[^'\\]|\\.)*'", TokenType.STRING),
        (r'\d+\.\d+([eE][+-]?\d+)?', TokenType.FLOAT),
        (r'\d+([eE][+-]?\d+)?', TokenType.INTEGER),
        (r'[a-zA-Z_][a-zA-Z0-9_]*', TokenType.IDENTIFIER),
        (r'==|!=|<=|>=|<|>', TokenType.COMPARISON),
        (r'\+\+|--|&&|\|\||<<|>>', TokenType.OPERATOR),
        (r'\+=|-=|\*=|/=|%=|&=|\|=|\^=', TokenType.ASSIGNMENT),
        (r'[+\-*/%&|^~!]', TokenType.OPERATOR),
        (r'=', TokenType.ASSIGNMENT),
        (r'[(){}\[\];,:.?]', TokenType.DELIMITER),
        (r'\n', TokenType.NEWLINE),
        (r'[ \t]+', TokenType.WHITESPACE),
    ]
    
    def __init__(self, source_code: str):
        self.source = source_code
        self.tokens: List[Token] = []
        self.errors: List[Token] = []
        self.position = 0
        self.line = 1
        self.column = 1
    
    def analyze(self) -> Tuple[List[Token], List[Token]]:
        while self.position < len(self.source):
            match_found = False
            
            for pattern, token_type in self.TOKEN_PATTERNS:
                regex = re.compile(pattern)
                match = regex.match(self.source, self.position)
                
                if match:
                    lexeme = match.group(0)
                    
                    if token_type == TokenType.IDENTIFIER and lexeme in self.KEYWORDS:
                        token_type = TokenType.KEYWORD
                    
                    if token_type not in (TokenType.WHITESPACE,):
                        token = Token(token_type, lexeme, self.line, self.column)
                        self.tokens.append(token)
                    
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
    area = width * height  // Simple multiplication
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

st.title("🔍 Lexical Analyzer")
st.markdown("*Tokenize and analyze source code for a simple programming language*")

st.markdown("---")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Source Code Input")
    
    example_choice = st.selectbox(
        "Load example code:",
        ["Custom"] + list(EXAMPLE_CODES.keys())
    )
    
    if example_choice != "Custom":
        default_code = EXAMPLE_CODES[example_choice]
    else:
        default_code = st.session_state.get('source_code', '')
    
    source_code = st.text_area(
        "Enter your source code:",
        value=default_code,
        height=400,
        key="code_input",
        placeholder="Enter your code here..."
    )
    
    analyze_button = st.button("🔍 Analyze Code", type="primary", use_container_width=True)

with col2:
    st.subheader("📊 Analysis Results")
    
    if analyze_button and source_code.strip():
        analyzer = LexicalAnalyzer(source_code)
        tokens, errors = analyzer.analyze()
        
        visible_tokens = [t for t in tokens if t.type != TokenType.NEWLINE]
        
        st.markdown(f"**Total Tokens:** {len(visible_tokens)} | **Errors:** {len(errors)}")
        
        if errors:
            st.error(f"⚠️ Found {len(errors)} invalid token(s)")
            for err in errors:
                st.warning(f"Line {err.line}, Column {err.column}: Invalid character '{err.lexeme}'")
        
        st.markdown("---")
        
        st.markdown("### Token Table")
        
        table_data = []
        for i, token in enumerate(visible_tokens, 1):
            color = get_token_color(token.type)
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
                height=400
            )
        
        st.markdown("---")
        st.markdown("### Token Statistics")
        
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
    | **INTEGER** | Whole numbers | `42`, `100`, `0` |
    | **FLOAT** | Decimal numbers | `3.14`, `2.5`, `1.0e10` |
    | **STRING** | Text in quotes | `"hello"`, `'world'` |
    | **OPERATOR** | Arithmetic/logical operators | `+`, `-`, `*`, `/`, `&&`, `\|\|` |
    | **COMPARISON** | Comparison operators | `==`, `!=`, `<`, `>`, `<=`, `>=` |
    | **ASSIGNMENT** | Assignment operators | `=`, `+=`, `-=`, `*=` |
    | **DELIMITER** | Punctuation/brackets | `(`, `)`, `{`, `}`, `;`, `,` |
    | **COMMENT** | Code comments | `// comment`, `# comment` |
    | **ERROR** | Invalid characters | Unrecognized symbols |
    """)

st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888;'>"
    "Lexical Analyzer for Simple Programming Language"
    "</div>",
    unsafe_allow_html=True
)
