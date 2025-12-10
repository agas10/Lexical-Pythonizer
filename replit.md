# Lexical Analyzer

A Python-based lexical analyzer web application for tokenizing simple programming language code.

## Overview

This Streamlit application provides an interactive lexical analyzer that breaks down source code into tokens, classifying them by type (keywords, identifiers, operators, literals, delimiters) with support for multiple programming language syntax patterns.

## Features

- **Code Input**: Text area for entering source code with example code snippets
- **Multi-Language Support**: Configurable syntax patterns for Python, C/C++, JavaScript/TypeScript, Java, and a general-purpose mode
- **Token Classification**: 
  - Keywords, Identifiers, Integers, Floats, Strings
  - Operators, Comparison operators, Assignment operators
  - Delimiters, Comments, Error tokens
- **Position Tracking**: Line and column numbers for each token
- **Symbol Table**: Shows identifier usage with occurrence counts and line references
- **Downloadable Reports**: Export analysis results in CSV or JSON format
- **Error Detection**: Highlights invalid tokens with position information
- **Color-Coded Statistics**: Visual token type distribution

## Project Structure

```
├── app.py                    # Main Streamlit application
├── .streamlit/
│   └── config.toml          # Streamlit server configuration
├── pyproject.toml           # Python dependencies
└── replit.md                # Project documentation
```

## Running the Application

The application runs on port 5000:
```bash
streamlit run app.py --server.port 5000
```

## Architecture

### LexicalAnalyzer Class
- Configurable token patterns based on selected language
- Regex-based pattern matching with priority ordering
- Symbol table generation for identifier tracking
- Error token creation for unrecognized characters

### Token Types
- KEYWORD, IDENTIFIER, INTEGER, FLOAT, STRING
- OPERATOR, COMPARISON, ASSIGNMENT
- DELIMITER, COMMENT, NEWLINE, WHITESPACE, ERROR

### Language Configurations
Each language has specific:
- Keyword sets
- Comment patterns (single-line, multi-line)
- String literal patterns (including template literals, f-strings)

## Dependencies

- streamlit >= 1.52.1
- Python 3.11+ (built-in: re, json, csv, io, dataclasses, enum, collections)
