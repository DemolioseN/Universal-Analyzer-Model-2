def outer(value):
    def inner(item):
        if item:
            return item
    return inner(value)