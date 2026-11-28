def largestRectangle(h):
    h = h + [0]
    stack = []
    best = 0
    for i, cur in enumerate(h):
        while stack and h[stack[-1]] >= cur:
            height = h[stack.pop()]
            left = stack[-1] if stack else -1
            best = max(best, height * (i - left - 1))
        stack.append(i)
    return best
