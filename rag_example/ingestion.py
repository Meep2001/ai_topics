from pathlib import Path

def load_markdown(document_path: str | Path) -> str:
    path = Path(document_path)
    if not path.exists():
        raise FileNotFoundError(f'Could not find path: {document_path}')
    if path.suffix.lower() not in {'.md', '.txt'}:
        raise ValueError(f'The first version supports .md, .txt')
    
    text = path.read_text(encoding='utf-8')
    if not text.strip():
        raise ValueError(f'Document is empty: {path}')
    return text
    
    