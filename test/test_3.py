from preprocessing.sematic_1 import normalize_for_semantic


def test_remove_urls_keep_semantics():
    text = "AI giúp con người trong y tế. https://abc.com"
    result = normalize_for_semantic(text)

    assert "http" not in result
    assert "AI giúp con người trong y tế." in result


def test_keep_punctuation_and_casing():
    text = "Hòa bình, Tự do & Hạnh phúc!!!"
    result = normalize_for_semantic(text)

    # punctuation should be preserved
    assert "," in result
    assert "!" in result

    # casing should be preserved
    assert "Hòa bình" in result


def test_remove_html_tags():
    text = "<p>AI giúp <b>con người</b></p>"
    result = normalize_for_semantic(text)

    assert "<p>" not in result
    assert "<b>" not in result
    assert "AI giúp con người" in result


def test_whitespace_normalization():
    text = "AI   giúp    con    người"
    result = normalize_for_semantic(text)

    assert result == "AI giúp con người"


def test_empty_input():
    assert normalize_for_semantic("") == ""
    assert normalize_for_semantic(None) == ""


# =========================
# Run manually (NO pytest)
# =========================
if __name__ == "__main__":
    print("Running semantic_normalizer tests...\n")

    tests = [
        test_remove_urls_keep_semantics,
        test_keep_punctuation_and_casing,
        test_remove_html_tags,
        test_whitespace_normalization,
        test_empty_input,
    ]

    for test in tests:
        try:
            test()
            print(f"✅ {test.__name__} PASSED")
        except AssertionError:
            print(f"❌ {test.__name__} FAILED")
            raise

    print("\n🎉 ALL SEMANTIC NORMALIZER TESTS PASSED")
