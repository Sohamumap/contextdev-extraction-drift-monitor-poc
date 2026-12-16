from drift import field_stats, compare, value_changes
S = {"price": "price", "url": "url"}

def test_valid_price_and_url():
    st = field_stats([{"price": "$1.00", "url": "https://x"}], S)
    assert st["price"] == {"fill": 1.0, "valid": 1.0} and st["url"]["valid"] == 1.0

def test_filled_but_invalid():
    st = field_stats([{"price": "Add to cart", "url": "/rel"}], S)
    assert st["price"]["fill"] == 1.0 and st["price"]["valid"] == 0.0

def test_compare_flags_drop():
    a = field_stats([{"price": "$1.00", "url": "https://x"}] * 4, S)
    b = field_stats([{"price": "oops", "url": "https://x"}] * 4, S)
    assert compare(a, b) == [{"field": "price", "metric": "valid", "before": 1.0, "after": 0.0}]

def test_value_changes():
    assert value_changes([{"k": 1, "p": "$1.00"}], [{"k": 1, "p": "$2.00"}], "k")[0]["changes"] == {"p": ("$1.00", "$2.00")}
