def chunk_text(text, source, page=None, chunk_size=100, overlap =20):
    if chunk_size<=0:
        raise ValueError('chunk size must be positive')
    if(overlap<0 or overlap>=chunk_size):
        raise ValueError('Overlap must be between 0 and chunk_size')
    chunks = []
    start = 0
    chunk_id = 0
    while(start<len(text)):
        end = start+chunk_size
        chunk = text[start:end]
        chunks.append({
            "chunk":chunk,
            "metadata": {
                "source": source,
                "page": page,
                "chunk_id": chunk_id,
                "end_char": min(end, len(text))
            }
        })
        chunk_id+=1
        start+= chunk_size - overlap
    return chunks

text = """
Machine learning is a branch of artificial intelligence.
It enables computers to learn patterns from data.
Supervised learning uses labelled data to train models.
Unsupervised learning identifies patterns in unlabelled data.
"""

chunks = chunk_text(text, source="text")
for index, chunk in enumerate(chunks):
    print(f'Index: {index+1}')
    print(chunk)
    