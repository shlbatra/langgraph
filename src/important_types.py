from typing import TypedDict, TypeVar, Generic
from typing import Union, Optional, Dict, Any

# Type safety reducing run time errors by ensuring that dictionaries have specific structure
class Movie(TypedDict):
    title: str
    year: int
    rating: float

movie = Movie(title="Inception", year=2010, rating=8.8)

def square(x: Union[int, float]) -> Union[int, float]:
    return x * x

x = square(5)  # x is inferred as int
y = square(3.5)  # y is inferred as float

# Can be string or None 
def nice_message(name: Optional[str] = None) -> str:
    if name:
        return f"Hello, {name}!"
    else:
        return "Hello, stranger!"
    
print(nice_message("Alice"))
print(nice_message())

def print_value(s: Any) -> None:
    print(f"Value: {s}")

print_value(42)
print_value("Hello, World!")

square = lambda x: x * x
print(square(6))  # Output: 36

nums = [1, 2, 3, 4, 5]
squares = list(map(lambda x: x * x, nums))
print(squares)  # Output: [1, 4, 9, 16