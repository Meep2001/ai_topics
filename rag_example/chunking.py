
import re


# 1. Split document into paragraphs
def split_into_paragraphs(text):
    blocks = re.split(r"\n\s*\n", text)
    return [block.strip() for block in blocks if block.strip()]


# 2. Detect Markdown headings
def get_heading(paragraph):
    match = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", paragraph)
    return match.group(1).strip() if match else None


# 3. Create and store a chunk
def save_chunk(chunks, parts, heading, source, chunk_id, start, end):
    body = "\n\n".join(parts).strip()

    if not body:
        return chunk_id

    prefix = f"Section: {heading}\n\n" if heading != "Document" else ""

    chunks.append({
        "id": chunk_id,
        "text": prefix + body,
        "metadata": {
            "source": source,
            "section": heading,
            "chunk_id": chunk_id,
            "start_char": start,
            "end_char": end
        }
    })

    return chunk_id + 1


# 4. Split oversized paragraphs into overlapping pieces
def split_large_paragraph(paragraph, heading, source, chunks, chunk_id,
                          chunk_size, overlap):

    step = chunk_size - overlap

    for start in range(0, len(paragraph), step):
        piece = paragraph[start:start + chunk_size]

        chunk_id = save_chunk(
            chunks, [piece], heading, source, chunk_id,
            start, min(start + chunk_size, len(paragraph))
        )

        if start + chunk_size >= len(paragraph):
            break

    return chunk_id


# 5. Get paragraphs to carry forward for overlap
def get_overlap_parts(parts, overlap):
    carry = []
    carried_chars = 0

    for part in reversed(parts):
        if carried_chars + len(part) > overlap:
            break

        carry.insert(0, part)
        carried_chars += len(part) + 2

    return carry


# 6. Main chunking function
def chunk_document(text, source, chunk_size=1200, overlap=200):

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    paragraphs = split_into_paragraphs(text)

    chunks = []
    current_parts = []
    current_length = 0
    current_heading = "Document"
    chunk_id = 0
    char_cursor = 0

    for paragraph in paragraphs:

        heading = get_heading(paragraph)

        if heading:
            current_heading = heading

        # Handle paragraphs larger than chunk_size
        if len(paragraph) > chunk_size:

            if current_parts:
                chunk_id = save_chunk(
                    chunks, current_parts, current_heading, source,
                    chunk_id, char_cursor, char_cursor + current_length
                )

                current_parts = []
                current_length = 0

            chunk_id = split_large_paragraph(
                paragraph, current_heading, source, chunks,
                chunk_id, chunk_size, overlap
            )

            char_cursor += len(paragraph) + 2
            continue

        # Calculate proposed chunk size
        proposed_length = current_length + len(paragraph)

        if current_parts:
            proposed_length += 2

        # Save current chunk if the next paragraph exceeds the limit
        if current_parts and proposed_length > chunk_size:

            old_parts = current_parts
            old_length = current_length

            chunk_id = save_chunk(
                chunks, old_parts, current_heading, source,
                chunk_id, char_cursor, char_cursor + old_length
            )

            # Carry previous paragraphs for overlap
            current_parts = get_overlap_parts(old_parts, overlap)

            current_length = sum(len(p) for p in current_parts)
            current_length += max(0, len(current_parts) - 1) * 2

            if current_length + len(paragraph) + (2 if current_parts else 0) > chunk_size:
                current_parts = []
                current_length = 0

        # Add paragraph to current chunk
        current_parts.append(paragraph)

        current_length += len(paragraph)

        if len(current_parts) > 1:
            current_length += 2

        char_cursor += len(paragraph) + 2

    # Save final remaining chunk
    if current_parts:
        chunk_id = save_chunk(
            chunks, current_parts, current_heading, source,
            chunk_id, max(0, char_cursor - current_length), char_cursor
        )
    print('A-->', chunks)
    return chunks
