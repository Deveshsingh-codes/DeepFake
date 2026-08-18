from app.security.masking import mask_sensitive


def test_sensitive_values_are_masked():
    result = mask_sensitive("ID 1234 5678 9012 PAN ABCDE1234F email person@example.com")
    assert "1234 5678 9012" not in result
    assert "ABCDE1234F" not in result
    assert "person@example.com" not in result