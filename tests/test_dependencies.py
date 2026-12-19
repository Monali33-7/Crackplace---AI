def test_tokenizers_supports_chroma_truncation():
    # Chroma's embedding code calls Tokenizer.enable_truncation, which
    # tokenizers 1.0.0 removed. This test fails fast if that happens again.
    from tokenizers import Tokenizer

    assert hasattr(Tokenizer, "enable_truncation")


def test_chroma_imports():
    import chromadb  # noqa: F401
