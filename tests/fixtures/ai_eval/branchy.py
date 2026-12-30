def classify(value, enabled, authorized):
    if enabled and authorized:
        if value:
            for item in value:
                if item:
                    return item
    return None