""" Construct a treemap.
Author: Jack Bernstein-Sheehan
Credits: 

Example use:  python3 mapper.py data/small_flat.json 500 500
"""

# Standard Python library modules
import logging
import doctest

# Project modules, provided
import geometry
import display

# Enable logging with log.debug(msg), log.info(msg), etc.
logging.basicConfig()
log = logging.getLogger(__name__)  # Log messages will look like "DEBUG:mapper:msg"
log.setLevel(logging.WARN)   # Change to logging.INFO to suppress debugging messages


# Layout works with integers, floating point numbers, or a mix of the two.
Real = int | float    # Named type for use in type annotations
type Nest = Real | list[Nest] | dict[str, Nest] | tuple[str, Nest]

def badness(target: Real, candidate: Real) -> Real: 
    """How far is the candidate from the target?"""
    return abs(candidate - target)

def bisect(li: list[Real]) -> tuple[list[Real], list[Real]]:
    """Returns (prefix, suffix) such that prefix+suffix == items
    and abs(sum(prefix) - sum(suffix)) is minimal.
    Breaks tie in favor of earlier split, e.g., bisect([1,5,1]) == ([1], [5, 1]).
    Requires len(items) >= 2, and all elements of items positive.

    >>> bisect([1, 1, 2])  # Perfect balance
    ([1, 1], [2])
    >>> bisect([1.5, 1.5, 3.0])  # Similar, works with floats
    ([1.5, 1.5], [3.0])
    >>> bisect([2.0, 1, 1.0])  # Perfect balance, mixed
    ([2.0], [1, 1.0])
    >>> bisect([1, 2, 1])  # Equally bad either way; split before pivot
    ([1], [2, 1])
    >>> bisect([6, 5, 4, 3, 2, 1])  # Must include element at split
    ([6, 5], [4, 3, 2, 1])
    >>> bisect([1, 2, 3, 4, 5])
    ([1, 2, 3], [4, 5])
    >>> bisect([1, 1, [1, 1]])
    ([1, 1], [[1, 1]])
    >>> bisect([[3, 3], 5, [2, 2], [1, 1, 1]])
    ([[3, 3], 5], [[2, 2], [1, 1, 1]])
    """
    assert len(li) >= 2, f"Cannot bisect {li}; length must be at least 2"
    assert isinstance(li, list), f"bisect is only for lists, can't split {li}"

    log.debug(f"Bisecting {li}")

    target_sum = deep_sum(li) / 2

    partials: list[Real] = []
    running = 0
    for x in li:
        running += deep_sum(x)
        partials.append(running)
    best_index = 1
    best_badness = badness(target_sum, partials[0])

    for i in range(1, len(li) - 1):
        prefix_sum = partials[i]
        current_badness = badness(target_sum, prefix_sum)
        if  current_badness < best_badness:
            best_badness = current_badness
            best_index = i + 1
    return li[:best_index], li[best_index:]

def treemap(values: list[Real], width: int, height: int):
    """Create treemap of values in width x height pixel display
    in Tk interface and in SVG file written to treemap.svg.
    """
    display.init(width, height)
    area = geometry.Rect(geometry.Point(0, 0),
                         geometry.Point(width, height))
    layout(values, area)
    display.wait_close()

def deep_sum(nest: Nest) -> Real:
    """Returns the total of all numbers in the Nest.
    >>> deep_sum(12)
    12
    >>> deep_sum([12, 13, 10])
    35
    >>> deep_sum([[7, 3], [1, [2, 7]], 10])
    30
    >>> deep_sum([[1.0, 2.0], [3, 4]])
    10.0
    >>> deep_sum({ "Cake": { "Chocolate": 10, "Carrot": 4 }, "Ice Cream": 15 })
    29
    """
    
    log.debug(f"Summing {nest}")

    if isinstance(nest, (int, float)):
            return nest
    
    if isinstance(nest, tuple):
        key, value = nest
        return deep_sum(value)
    
    if isinstance(nest, dict):
        total  = 0
        for k in nest:
            total += deep_sum(nest[k])
        return total
    
    tot = 0
    for el in nest:
        tot += deep_sum(el)
    return tot

def layout(items: list[Real], rect: geometry.Rect):
    """Lay elements of items out in rectangle.
    Version 0 (skeleton code) just takes a slice off the canvas for
    each rectangle.  You will replace it with much better recursive
    layouts.
    """
    
    # Base case
    if isinstance(items, (int, float)):
        display.draw_tile(rect, items)
    
    # Recursive: items is a list
    if isinstance(items, list):
        # Base cases
        if len(items) == 1 and isinstance(items[0], (int, float)):
            display.draw_tile(rect, items[0])
            return
        if len(items) == 1:
            layout(items[0], rect)
            return        

        left_li, right_li = bisect(items)
        proportion = deep_sum(left_li) / deep_sum(items)
        left, right = rect.split(proportion)
            
        layout(left_li, left)
        layout(right_li, right)

    # Dict
    if isinstance(items, dict):
        nest = list(items.items())
        layout(nest, rect)
    
    # Tuple
    if isinstance(items, tuple):
        key, val = items
        if isinstance(val, (float, int)):
            display.draw_tile(rect, f'{key}\n{val}')
        else:
            display.begin_group(rect, key, deep_sum(val))
            layout(val, rect)
            display.end_group()
            
if __name__ == "__main__":
    doctest.testmod()