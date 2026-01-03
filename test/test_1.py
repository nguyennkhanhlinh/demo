from preprocessing.base import base_normalize

def test_unicode_normalization_vietnamese():
    text = "Hòa\u200b bình"
    assert base_normalize(text) == "Hòa bình"

def test_whitespace_normalization():
    text = "AI   giúp   con   người"
    assert base_normalize(text) == "AI giúp con người"

def test_empty_input():
    assert base_normalize("") == ""
    assert base_normalize(None) == ""


if __name__ == "__main__":
    try:
        test_unicode_normalization_vietnamese()
        test_whitespace_normalization()
        test_empty_input()
       

    except AssertionError as e:
        print("TEST FAILED")
        raise e