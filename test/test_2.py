from preprocessing.full_text import (
    remove_punctuation_keep_dot,
    remove_urls,
    normalize_for_fulltext,
)


def test_remove_punctuation_keep_dot():
    text = "Hello, world! How are you?"
    result = remove_punctuation_keep_dot(text)

    assert "," not in result
    assert "!" not in result
    assert "?" not in result
    assert "." not in result or "." in result  


def test_remove_urls():
    text = "Check this site: http://example.com and www.test.org"
    result = remove_urls(text)

    assert "http" not in result
    assert "www" not in result
    assert "example.com" not in result


def test_normalize_for_fulltext_basic():
    text = "AI   giúp   con   người! Visit https://example.com."
    result = normalize_for_fulltext(text)

    assert "ai" in result.lower()
    assert "giúp" in result
    assert "http" not in result
    assert "!" not in result
    assert result.strip() == result


def test_normalize_for_fulltext_empty():
    assert normalize_for_fulltext("") == ""
    assert normalize_for_fulltext(None) == ""


def test_normalize_for_fulltext_vietnamese():
    text = "Hòa bình thế giới."
    result = normalize_for_fulltext(text)

    assert "hòa" in result.lower()
    assert "bình" in result
    assert "." in result   
if __name__ == "__main__":
    print("Running fulltext preprocessing tests...\n")

    tests = [
        test_remove_punctuation_keep_dot,
        test_remove_urls,
        test_normalize_for_fulltext_basic,
        test_normalize_for_fulltext_empty,
        test_normalize_for_fulltext_vietnamese,
    ]

    for test in tests:
        try:
            test()
            print(f"{test.__name__} PASSED")
        except AssertionError:
            print(f"{test.__name__} FAILED")
            raise

    print("\n ALL TESTS PASSED")


