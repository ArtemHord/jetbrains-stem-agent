DATASET = [
    {
        "name": "is_prime",
        "buggy_code": """
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, n + 1):
        if n % i == 0:
            return False
    return True
""",
        "correct_code": """
def is_prime(n):
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True
""",
        "tests": """
def test_is_prime():
    assert is_prime(2) == True
    assert is_prime(7) == True
    assert is_prime(4) == False
    assert is_prime(1) == False
    assert is_prime(97) == True
""",
        "bug_type": "off_by_one_upper_bound"
    },
    {
        "name": "average",
        "buggy_code": """
def average(numbers):
    return sum(numbers) // len(numbers)
""",
        "correct_code": """
def average(numbers):
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)
""",
        "tests": """
def test_average():
    assert average([1, 2, 3, 4]) == 2.5
    assert average([10, 20]) == 15
    assert average([]) == 0
""",
        "bug_type": "integer_division_and_empty"
    },
    {
        "name": "binary_search",
        "buggy_code": """
def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low < high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
""",
        "correct_code": """
def binary_search(arr, target):
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = (low + high) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1
""",
        "tests": """
def test_binary_search():
    assert binary_search([1,2,3,4,5], 3) == 2
    assert binary_search([1,2,3,4,5], 5) == 4
    assert binary_search([1,2,3,4,5], 1) == 0
    assert binary_search([1,2,3,4,5], 6) == -1
    assert binary_search([42], 42) == 0
""",
        "bug_type": "off_by_one_loop_bound"
    },
    {
        "name": "flatten",
        "buggy_code": """
def flatten(nested):
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(item)
        else:
            result.append(item)
    return result
""",
        "correct_code": """
def flatten(nested):
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result
""",
        "tests": """
def test_flatten():
    assert flatten([1, [2, 3]]) == [1, 2, 3]
    assert flatten([1, [2, [3, 4]]]) == [1, 2, 3, 4]
    assert flatten([]) == []
    assert flatten([[1, [2, [3]]], 4]) == [1, 2, 3, 4]
""",
        "bug_type": "missing_recursion"
    },
    {
        "name": "count_vowels",
        "buggy_code": """
def count_vowels(s):
    vowels = 'aeiou'
    return sum(1 for c in s if c in vowels)
""",
        "correct_code": """
def count_vowels(s):
    vowels = 'aeiouAEIOU'
    return sum(1 for c in s if c in vowels)
""",
        "tests": """
def test_count_vowels():
    assert count_vowels("hello") == 2
    assert count_vowels("HELLO") == 2
    assert count_vowels("xyz") == 0
    assert count_vowels("AeIoU") == 5
""",
        "bug_type": "case_sensitivity"
    },
    {
        "name": "remove_duplicates",
        "buggy_code": """
def remove_duplicates(lst):
    seen = set()
    result = []
    for x in reversed(lst):
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result
""",
        "correct_code": """
def remove_duplicates(lst):
    seen = set()
    result = []
    for x in lst:
        if x not in seen:
            seen.add(x)
            result.append(x)
    return result
""",
        "tests": """
def test_remove_duplicates():
    assert remove_duplicates([1, 2, 2, 3, 1]) == [1, 2, 3]
    assert remove_duplicates(['a', 'b', 'a', 'c']) == ['a', 'b', 'c']
    assert remove_duplicates([]) == []
""",
        "bug_type": "lost_order"
    },
    {
        "name": "fibonacci",
        "buggy_code": """
def fibonacci(n):
    if n <= 1:
        return 1
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
""",
        "correct_code": """
def fibonacci(n):
    if n == 0:
        return 0
    if n == 1:
        return 1
    a, b = 0, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return b
""",
        "tests": """
def test_fibonacci():
    assert fibonacci(0) == 0
    assert fibonacci(1) == 1
    assert fibonacci(2) == 1
    assert fibonacci(7) == 13
    assert fibonacci(10) == 55
""",
        "bug_type": "wrong_base_case"
    },
    {
        "name": "is_palindrome",
        "buggy_code": """
def is_palindrome(s):
    return s == s[::-1]
""",
        "correct_code": """
def is_palindrome(s):
    cleaned = ''.join(c.lower() for c in s if c.isalnum())
    return cleaned == cleaned[::-1]
""",
        "tests": """
def test_is_palindrome():
    assert is_palindrome("racecar") == True
    assert is_palindrome("Race Car") == True
    assert is_palindrome("hello") == False
    assert is_palindrome("A man a plan a canal Panama") == True
""",
        "bug_type": "missing_normalization"
    },
    {
        "name": "append_to",
        "buggy_code": """
def append_to(item, lst=[]):
    lst.append(item)
    return lst
""",
        "correct_code": """
def append_to(item, lst=None):
    if lst is None:
        lst = []
    lst.append(item)
    return lst
""",
        "tests": """
def test_append_to():
    assert append_to(1) == [1]
    assert append_to(2) == [2]
    assert append_to(3, [10]) == [10, 3]
""",
        "bug_type": "mutable_default_arg"
    },
    {
        "name": "celsius_to_fahrenheit",
        "buggy_code": """
def celsius_to_fahrenheit(c):
    return c * 9 / 5 - 32
""",
        "correct_code": """
def celsius_to_fahrenheit(c):
    return c * 9 / 5 + 32
""",
        "tests": """
def test_celsius_to_fahrenheit():
    assert celsius_to_fahrenheit(0) == 32
    assert celsius_to_fahrenheit(100) == 212
    assert celsius_to_fahrenheit(-40) == -40
""",
        "bug_type": "wrong_arithmetic_op"
    },
    {
        "name": "safe_length",
        "buggy_code": """
def safe_length(s):
    return len(s)
""",
        "correct_code": """
def safe_length(s):
    if s is None:
        return 0
    return len(s)
""",
        "tests": """
def test_safe_length():
    assert safe_length("hello") == 5
    assert safe_length("") == 0
    assert safe_length(None) == 0
""",
        "bug_type": "missing_None_handling"
    },
    {
        "name": "find_max_index",
        "buggy_code": """
def find_max_index(arr):
    max_val = arr[0]
    max_idx = 0
    for i in range(len(arr)):
        if arr[i] > max_val:
            max_val = arr[i]
            max_idx = i - 1
    return max_idx
""",
        "correct_code": """
def find_max_index(arr):
    max_val = arr[0]
    max_idx = 0
    for i in range(len(arr)):
        if arr[i] > max_val:
            max_val = arr[i]
            max_idx = i
    return max_idx
""",
        "tests": """
def test_find_max_index():
    assert find_max_index([1, 3, 2]) == 1
    assert find_max_index([5, 1, 4, 2]) == 0
    assert find_max_index([1, 2, 3, 4, 5]) == 4
""",
        "bug_type": "wrong_index_in_iteration"
    },
    {
        "name": "percentage",
        "buggy_code": """
def percentage(part, whole):
    return (part // whole) * 100
""",
        "correct_code": """
def percentage(part, whole):
    return (part / whole) * 100
""",
        "tests": """
def test_percentage():
    assert percentage(1, 4) == 25.0
    assert percentage(3, 8) == 37.5
    assert percentage(50, 100) == 50.0
""",
        "bug_type": "integer_overflow_or_floor"
    },
    {
        "name": "first_n",
        "buggy_code": """
def first_n(lst, n):
    return lst[:n-1]
""",
        "correct_code": """
def first_n(lst, n):
    return lst[:n]
""",
        "tests": """
def test_first_n():
    assert first_n([1, 2, 3, 4, 5], 3) == [1, 2, 3]
    assert first_n([1, 2, 3], 1) == [1]
    assert first_n([], 5) == []
    assert first_n(['a', 'b', 'c'], 2) == ['a', 'b']
""",
        "bug_type": "off_by_one_in_slice"
    },
]


DISCOVERY = DATASET[:3]    # 3 examples
VALIDATION = DATASET[3:9]  # 6 for self-eval
TEST = DATASET[9:14]       # 5 for final test
