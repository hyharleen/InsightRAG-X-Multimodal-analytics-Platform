def retrieve_chunks(
    vector_store,
    query
):

    return vector_store.similarity_search(
        query,
        k=3
    )