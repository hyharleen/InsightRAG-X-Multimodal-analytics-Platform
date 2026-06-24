from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_text(text):

    if not text or not text.strip():
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    return splitter.split_text(text)
